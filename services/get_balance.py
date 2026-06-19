import asyncio

import requests
import os
import pandas as pd
from datetime import datetime
import logging  # https://docs.python.org/3/howto/logging.html
from dotenv import load_dotenv # https://github.com/theskumar/python-dotenv
from services.read_from_db import read_clients
from save_to_db import save_balance_to_db
from tg_bot.tg_my_bot import send_message
from get_cost import get_cost_by_7_days

load_dotenv()  # take environment variables


# Конвертация в Unix-timestamp
date_unix = int(datetime.now().timestamp()) # 1736679344
# Обратное преобразование в datetime
unix_to_datetime = datetime.fromtimestamp(date_unix) # 2025-01-12 13:55:44
# дата в строку (без времени)
date_now = str(unix_to_datetime.date()) # 2025-01-12

# Включение адаптации поведения под будущие версии pandas
pd.set_option('future.no_silent_downcasting', True)
pd.set_option('display.max_columns', None)  # Выводить все колонки
pd.set_option('display.width', None)  # Выводить без переноса

# Определяем путь к текущему файлу
current_dir = os.path.dirname(os.path.abspath(__file__))
# Переходим на уровень выше (корень проекта)
project_dir = os.path.dirname(current_dir)

# Файл лога и параметры логирования
log_filename = os.path.join(project_dir, 'logs', 'get_balance' + '.log')
# Уровень логирования - только ошибки с перезаписью файла
logging.basicConfig(filename=log_filename, filemode='w', level=logging.INFO)
# Дата запуска файла передается как ошибка (уровень лога - только ошибки)
logging.info(datetime.now())
logging.info(log_filename)
logging.error('error log test')
print('Лог файл: ', log_filename, ' подключен')

# URL v4 API для получения баланса
URL_balance = 'https://api.direct.yandex.ru/live/v4/json/'

#Данные по балансам
save_data = {}

#Получаем клиентов из БД
clients = read_clients() # Список словарей
#print(clients)
for client in clients:
    #print(client)
    if client['is_active']:
        TOKEN = os.getenv(client['token_yandex']) # Токены сохраняются в переменных окружения
        yd_login =client['yd_login']
        client_name = client['name']
        client_id = client['id']
        save_data['_id'] = date_now + '_' + client_id
        body = {
            "method": "AccountManagement",
            "param": {
                "Action": "Get",
                "SelectionCriteria": {
                    "Logins": [yd_login]
                }
            },
            "token": TOKEN
        }
        # Отправка запроса
        response = requests.post(URL_balance, json=body)
        # Проверка статуса ответа
        if response.status_code == 200:
            response_json = response.json()
            # Извлечение баланса из ответа
            balance: float = float(response_json['data']['Accounts'][0]['Amount'])
            balance_vat: float = round((float(balance) * 1.2), 2)
            save_data['date'] = date_now
            save_data['timestamp'] = date_unix
            save_data['client_id'] = client_id
            save_data['client_name'] = client_name
            save_data['balance'] = balance
            save_data['balance_vat'] = balance_vat
            save_balance_to_db(save_data)

        else:
            balance: float = -22
            balance_vat: float = -22
            print(f'Ошибка: {response.status_code} - {response.text}')
            save_data['date'] = date_now
            save_data['timestamp'] = date_unix
            save_data['client_id'] = client_id
            save_data['client_name'] = client_name
            save_data['balance'] = balance
            save_data['balance_vat'] = balance_vat
            save_balance_to_db(save_data)

        # Получаем данные расхода за LAST_7_DAYS
        last_7_days_cost_df = get_cost_by_7_days(client_id, TOKEN)
        # Создаем новый DataFrame с нужными колонками
        result_df_cost = last_7_days_cost_df.pivot(index='Date', columns='AdNetworkType', values=['Clicks', 'Cost']).reset_index()
        # Заполняем отсутствующие значения NaN нулями
        result_df_cost = result_df_cost.fillna(0)
        # Переименовываем столбцы для соответствия формату
        result_df_cost.columns = [f'{col[1]}_{col[0]}' if col[1] else col[0] for col in result_df_cost.columns]
        # Убедимся, что все необходимые столбцы существуют, даже если они отсутствуют в данных
        for col in ['SEARCH_Clicks', 'SEARCH_Cost', 'AD_NETWORK_Clicks', 'AD_NETWORK_Cost']:
            if col not in result_df_cost.columns:
                result_df_cost[col] = 0
        # Переставляем столбцы в нужном порядке
        result_df_cost = result_df_cost[['Date', 'SEARCH_Clicks', 'SEARCH_Cost', 'AD_NETWORK_Clicks', 'AD_NETWORK_Cost']]
        # Добавляем новые столбцы SUM_Clicks и SUM_Cost
        result_df_cost['SUM_Clicks'] = result_df_cost['SEARCH_Clicks'].fillna(0) + result_df_cost['AD_NETWORK_Clicks'].fillna(0)
        result_df_cost['SUM_Cost'] = result_df_cost['SEARCH_Cost'].fillna(0) + result_df_cost['AD_NETWORK_Cost'].fillna(0)
        # Сброс индекса для получения столбца Date
        result_df_cost = result_df_cost.reset_index()
        # Преобразуем все столбцы, содержащие "Clicks", в int
        clicks_columns = result_df_cost.filter(like='Clicks').columns  # Находим все столбцы с "Clicks"
        result_df_cost[clicks_columns] = result_df_cost[clicks_columns].astype(int)  # Преобразуем их в int

        # Разделение result_df_cost на три части
        # 1. Значения SUM (включая Date)
        sum_columns = ['Date', 'SUM_Clicks', 'SUM_Cost']
        df_sum_cost = result_df_cost[sum_columns]
        # 2. Значения SEARCH (включая Date)
        search_columns = ['Date', 'SEARCH_Clicks', 'SEARCH_Cost']
        df_search_cost = result_df_cost[search_columns]
        # 3. Значения AD_NETWORK (включая Date)
        ad_network_columns = ['Date', 'AD_NETWORK_Clicks', 'AD_NETWORK_Cost']
        df_ad_network_cost = result_df_cost[ad_network_columns]

        sum_cost = round(result_df_cost['SUM_Cost'].sum(), 2)
        mean_coast = round(result_df_cost[result_df_cost['SUM_Cost'] > 0]['SUM_Cost'].mean(), 2)
        days_cost = len(result_df_cost[result_df_cost['SUM_Cost'] > 0]['SUM_Cost'])
        # Находим индекс строки с максимальным значением Cost
        # 2025-07 Добавлена защита от пустого фрейма в случае, если расхода не было, а клиент остался активен
        # Создаём placeholder-строку по умолчанию
        placeholder_row = pd.DataFrame([{
            'Date': 'Нет данных',
            'SUM_Cost': 0.0
        }]).iloc[0]
        if not result_df_cost.empty:
            max_cost_index = result_df_cost['SUM_Cost'].idxmax()
            # Выбираем строку с этим индексом
            max_cost_row = result_df_cost.loc[max_cost_index]
        else:
            max_cost_row = placeholder_row
            print("DataFrame пустой, невозможно найти максимальное значение.")

        # Выводим данные Date и Cost
        # print(f"Дата: {max_cost_row['Date']}, Расход: {max_cost_row['Cost']}")
        # print(sum_cost)
        # print(mean_coast)
        # print(days_cost)


        if balance_vat - float(client['min_reminder']) < 3000:
            attention_str = str(f"🧐 Внимание! низкий остаток средств 👇 \n")
        else: attention_str = ''

        print(attention_str)
        print(f"Клиент: {client_name}, login: {yd_login}")
        print(f"Текущий баланс: {balance:.2f} ₽")
        print(f"Текущий баланс с НДС: {balance_vat:.2f} ₽")
        print(f"по состоянию на {str(datetime.now().date())}")
        print(f"Неснижаемый остаток клиента: {client['min_reminder']:.2f} ₽")
        print(f"Плановый недельный расход: {(client['yd_budget']/4):.2f} ₽")
        print(f"Текущий недельный расход: {sum_cost:.2f} ₽")
        print(f"Текущий средний расход в день за 7 дней: {mean_coast:.2f} ₽")
        print(f"Дней с расходом за 7 дней: {days_cost}")
        print(f"Пиковый расход за последние 7 дней был: {max_cost_row['Date']}, Сумма: {max_cost_row['SUM_Cost']:.2f}")
        print(df_sum_cost)
        print(df_search_cost)
        print(df_ad_network_cost)

        print('---')

        tg_message_text = attention_str + str(f"Клиент: {client_name}, login: {yd_login} \n"
        f"Текущий баланс: {balance:.2f} ₽ \n"
        f"Текущий баланс с НДС: {balance_vat:.2f} ₽ \n"
        f"по состоянию на {str(datetime.now().date())} \n"
        f"Неснижаемый остаток клиента: {client['min_reminder']:.2f} ₽ \n"
        f"Плановый недельный расход: {(client['yd_budget'] / 4):.2f} ₽ \n"
        f"Текущий недельный расход: {sum_cost:.2f} ₽ \n"
        f"Текущий средний расход в день за 7 дней: {mean_coast:.2f} ₽ \n"
        f"Дней с расходом за 7 дней: {days_cost} \n"
        f"Пиковый расход за последние 7 дней был: {max_cost_row['Date']}, Сумма: {max_cost_row['SUM_Cost']:.2f} \n"
        f"{df_sum_cost}\n"
        f"{df_search_cost}\n"
        f"{df_ad_network_cost}\n"
                                              )
        asyncio.run(send_message(tg_message_text))
