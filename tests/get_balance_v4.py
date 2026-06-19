import requests
import os
import sys
from datetime import datetime
import sqlite3
import logging  # https://docs.python.org/3/howto/logging.html
from dotenv import load_dotenv # https://github.com/theskumar/python-dotenv

load_dotenv()  # take environment variables

# Определение рабочей директории для сохранения временных файлов и файлов доступа
current_dir = os.path.realpath(os.path.dirname(sys.argv[0]))
# print(f'Current directory: {current_dir}')
# Файл лога и параметры логирования
log_filename = os.path.join(current_dir, 'report_constructor' + '.log')
# Уровень логирования - только ошибки с перезаписью файла
logging.basicConfig(filename=log_filename, filemode='w', level=logging.INFO)
# Дата запуска файла передается как ошибка (уровень лога - только ошибки)
logging.info(datetime.now())
logging.info(log_filename)
logging.error('error log test')
print('Лог файл: ', log_filename, ' подключен')


# Укажите ваш OAuth-токен и логин клиента

TOKEN = os.getenv('TOKEN_ELAMA')
CLIENT_LOGIN = 'e-17430906'

# URL для XML API Яндекс. Директ
URL = 'https://api.direct.yandex.ru/live/v4/json/'

# Тело запроса
body = {
    "method": "AccountManagement",
    "param": {
        "Action": "Get",
        "SelectionCriteria": {
            "Logins": [CLIENT_LOGIN]
        }
    },
    "token": TOKEN
}

# Отправка запроса
response = requests.post(URL, json=body)

# Проверка статуса ответа
if response.status_code == 200:
    response_json = response.json()
    # Извлечение баланса из ответа
    balance = response_json['data']['Accounts'][0]['Amount']
    balance_vat = float(balance) * 1.2
    print(f"Текущий баланс: {float(balance):.2f} руб.")
    print(f"Текущий баланс с НДС: {float(balance_vat):.2f} руб.")
    print(f"по состоянию на {(datetime.now())}")
    save_data = {
        'balance': balance
            }

else:
    print(f'Ошибка: {response.status_code} - {response.text}')
    save_data = {
        'balance': 0
            }



def save_to_database(data):
    conn = sqlite3.connect('../db/yandex_direct_client_balance.db')
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS data_table (
        date INTEGER ,
        date_str TEXT PRIMARY KEY,
        balance REAL
    )
    ''')

    # Конвертация в Unix-таймштамп
    date_unix = int(datetime.now().timestamp())
    # Обратное преобразование в datetime
    unix_to_dt = datetime.fromtimestamp(date_unix)
    print(type(date_unix))
    print(unix_to_dt)

    date = str(unix_to_dt.date())
    print(date, 'type: ', type(date))

    balance_sum = data['balance']
    cursor.execute('''
    INSERT OR REPLACE INTO data_table (date, date_str, balance) VALUES (?, ?, ?)
    ''', (date_unix, date, balance_sum))

    conn.commit()
    conn.close()


save_to_database(save_data)