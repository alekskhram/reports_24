"""
Класс, обеспечивающий полный функционал для рекламных API
"""
import json
import time
from io import StringIO

import pandas as pd
import requests


class YandexAdAPI:
    """ Объект класса - клиент, с методами для API Yandex Direct """

    def __init__(self, client_login='', client_token=''):
        self.client_login = client_login
        self.client_token = client_token
        self.headers = {
            # OAuth-токен. Использование слова Bearer обязательно
            "Authorization": "Bearer " + self.client_token,
            # Логин клиента рекламного агентства
            "Client-Login": self.client_login,
            # Язык ответных сообщений
            "Accept-Language": "ru",
            # Режим формирования отчета
            "processingMode": "auto",
            # Формат денежных значений в отчете
            "returnMoneyInMicros": "false",
            # Не выводить в отчете строку с названием отчета и диапазоном дат
            "skipReportHeader": "true",
            # Не выводить в отчете строку с названиями полей
            "skipColumnHeader": "false",
            # Не выводить в отчете строку с количеством строк статистики
            "skipReportSummary": "true"
        }
        self.rep_url_v5 = 'https://api.direct.yandex.com/json/v5/reports'

    def get_data_from_v5_reports(self, body):
        """
        :return: Заданный отчет с любыми параметрами. Все данные возвращаются в виде Pandas Data Frame
        """
        # Адрес сервиса Reports для отправки JSON-запросов (регистрозависимый)
        rep_url = self.rep_url_v5
        # Создание HTTP-заголовков запроса
        headers = self.headers
        # Кодирование тела запроса в JSON
        body_json = json.dumps(body, indent=4)
        # --- Запуск цикла для выполнения запросов ---
        # Если получен HTTP-код 200, то выводится содержание отчета
        # Если получен HTTP-код 201 или 202, выполняются повторные запросы
        df_data = pd.DataFrame(index=[], columns=['no-data'])
        while True:
            try:
                req = requests.post(rep_url, body_json, headers=headers)
                req.encoding = 'utf-8'  # Принудительная обработка ответа в кодировке UTF-8
                if req.status_code == 400:
                    print("Параметры запроса указаны неверно или достигнут лимит отчетов в очереди")
                    print("RequestId: {}".format(req.headers.get("RequestId", False)))
                    print("JSON-код запроса: {}".format(body_json))
                    print("JSON-код ответа сервера: \n{}".format(req.json()))
                    break
                elif req.status_code == 200:
                    print("Отчет создан успешно")
                    # print("RequestId: {}".format(req.headers.get("RequestId", False)))
                    # Виртуальный файл txt в буфере для чтения pandas
                    table = StringIO(req.text)
                    # DF из ответа Директа
                    df_data = pd.read_csv(table, sep="\t")
                    # print(df_days) # Служебный вывод DF
                    break
                elif req.status_code == 201:
                    print("Отчет успешно поставлен в очередь в режиме офлайн")
                    retry_in = int(req.headers.get("retryIn", 60))
                    print("Повторная отправка запроса через {} секунд".format(retry_in))
                    print("RequestId: {}".format(req.headers.get("RequestId", False)))
                    time.sleep(retry_in)
                elif req.status_code == 202:
                    print("Отчет формируется в режиме офлайн")
                    retry_in = int(req.headers.get("retryIn", 60))
                    print("Повторная отправка запроса через {} секунд".format(retry_in))
                    print("RequestId:  {}".format(req.headers.get("RequestId", False)))
                    time.sleep(retry_in)
                elif req.status_code == 500:
                    print("При формировании отчета произошла ошибка. Попробуйте повторить запрос позднее")
                    print("RequestId: {}".format(req.headers.get("RequestId", False)))
                    print("JSON-код ответа сервера: \n{}".format(req.json()))
                    break
                elif req.status_code == 502:
                    print("Время формирования отчета превысило серверное ограничение.")
                    print("Попробуйте изменить параметры запроса - уменьшить период и количество запрашиваемых данных.")
                    print("JSON-код запроса: {}".format(body_json))
                    print("RequestId: {}".format(req.headers.get("RequestId", False)))
                    print("JSON-код ответа сервера: \n{}".format(req.json()))
                    break
                else:
                    print("Произошла непредвиденная ошибка")
                    print("RequestId:  {}".format(req.headers.get("RequestId", False)))
                    print("JSON-код запроса: {}".format(body_json))
                    print("JSON-код ответа сервера: \n{}".format(req.json()))
                    break
            # Обработка ошибки, если не удалось соединиться с сервером API Директа
            except ConnectionError:
                # В данном случае мы рекомендуем повторить запрос позднее
                print("Произошла ошибка соединения с сервером API")
                # Принудительный выход из цикла
                break
            # Если возникла какая-либо другая ошибка
            except Exception as err:
                # В данном случае мы рекомендуем проанализировать действия приложения
                print("Произошла непредвиденная ошибка: ", err)
                # Принудительный выход из цикла
                break
        return df_data

    def get_balance_from_v4(self):
        # ---Получение остатков бюджетов акаунтов через API 4 ---
        # Адрес сервиса Reports для отправки JSON-запросов (регистрозависимый)
        url4 = 'https://api.direct.yandex.ru/live/v4/json/'
        # Создание тела запроса
        body = {
            "method": "AccountManagement",
            "token": self.client_token,
            "locale": 'ru',
            "param": {
                "Action": 'Get',
                "SelectionCriteria": {
                    "Logins": [self.client_login]
                },
            }
        }
        # Кодирование тела запроса в JSON
        body_json = json.dumps(body, indent=4)
        # --- Запуск цикла для выполнения запросов ---
        # Если получен HTTP-код 200, то выводится содержание отчета
        # Если получен HTTP-код 201 или 202, выполняются повторные запросы
        req_api4_json = {}
        while True:
            try:
                req_api4 = requests.post(url4, body_json)
                req_api4.encoding = 'utf-8'  # Принудительная обработка ответа в кодировке UTF-8
                if req_api4.status_code == 200:
                    # print("Отчет по остатку бюджета аккаунта создан успешно")
                    # print("RequestId: {}".format(req_api4.headers.get("RequestId", False)))
                    req_api4_json = req_api4.json()  # Для последующего экспорта в JSON
                    # print("Содержание отчета: \n{}".format(u(req_api4.text)))
                    break
                else:
                    print("Произошла ошибка")
                    print("RequestId:  {}".format(req_api4.headers.get("RequestId", False)))
                    print("JSON-код запроса: {}".format(body_json))
                    print("JSON-код ответа сервера: \n{}".format(req_api4.json()))
                    break

            # Обработка ошибки, если не удалось соединиться с сервером API Директа
            except ConnectionError:
                # В данном случае мы рекомендуем повторить запрос позднее
                print("Произошла ошибка соединения с сервером API")
                # Принудительный выход из цикла
                break

            # Если возникла какая-либо другая ошибка
            except Exception as err:
                error_text = 'Произошла непредвиденная ошибка'
                print(error_text, err)
                pass
        # Остаток бюджета аккаунта
        amount = float(req_api4_json['data']['Accounts'][0]['Amount'])
        return amount


class YandexMetrikaAPI:
    BASE_URL = "https://api-metrika.yandex.net/stat/v1/data"
    BY_TIME_URL = 'https://api-metrika.yandex.net/stat/v1/data/bytime/'

    def __init__(self, oauth_token: str, counter_id: str):
        self.oauth_token = oauth_token
        self.counter_id = counter_id
        self.headers = {
            "Authorization": f"OAuth {self.oauth_token}"
        }

    def get_data(self, metrics: str, dimensions: str = None, date_range: tuple = None, **kwargs):
        """
        Получение данных из API Яндекс Метрики.

        :param metrics: Список метрик (например, "ym:s:visits, ym:s:pageviews")
        :param dimensions: Список измерений (например, "ym:s:date, ym:s:browser")
        :param date_range: Кортеж с датами начала и конца периода (например, ("2023-01-01", "2023-01-31"))
        :param kwargs: Дополнительные параметры запроса (например, filters, ids и т.д.)
        :return: JSON-ответ от API
        """
        params = {
            "ids": self.counter_id,
            "metrics": metrics,
        }

        if dimensions:
            params["dimensions"] = dimensions

        if date_range:
            params["date1"], params["date2"] = date_range

        # Добавляем дополнительные параметры, если они переданы
        params.update(kwargs)

        response = requests.get(self.BASE_URL, headers=self.headers, params=params)

        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Error fetching data from API: {response.status_code} - {response.text}")


    def get_data_by_time(self, metrics: str, dimensions: str = None, date_range: tuple = None, **kwargs):
        """
        Получение данных из API Яндекс Метрики по времени.

        :param metrics: Список метрик (например, "ym:s:visits, ym:s:pageviews")
        :param dimensions: Список измерений (например, "ym:s:date, ym:s:browser")
        :param date_range: Кортеж с датами начала и конца периода (например, ("2023-01-01", "2023-01-31"))
        :param kwargs: Дополнительные параметры запроса (например, filters, ids и т.д.)
        :return: JSON-ответ от API
        """
        params = {
            "ids": self.counter_id,
            "metrics": metrics,
        }

        if dimensions:
            params["dimensions"] = dimensions

        if date_range:
            params["date1"], params["date2"] = date_range

        # Добавляем дополнительные параметры, если они переданы
        params.update(kwargs)

        response = requests.get(self.BY_TIME_URL, headers=self.headers, params=params)

        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Error fetching data from API: {response.status_code} - {response.text}")


### --- ###
# Пример использования класса
if __name__ == "__main__":
    pass

### --- ###