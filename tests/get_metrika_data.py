import json
import os

import pandas as pd
from dotenv import load_dotenv

from api.yandex_api import YandexAdAPI, YandexMetrikaAPI

# Pandas options
pd.set_option('display.max_columns', None)  # Выводить все колонки
pd.set_option('display.width', None)  # Выводить без переноса


load_dotenv()  # take environment variables
TOKEN = os.getenv('TOKEN_ELAMA')
CLIENT_LOGIN = 'e-17430906'
YM_ID = '37676445'

client_ym = YandexMetrikaAPI(TOKEN, YM_ID)
metriks = 'ym:s:visits, ym:s:users, ym:s:favoriteGoalsReaches, ym:s:favoriteGoalsConversionRate'
dimensions = 'ym:s:automaticDirectPlatformType'
date_interval = ('30daysAgo', 'yesterday')

data = client_ym.get_data_by_time(
    metriks,
    dimensions,
    date_interval,
    group = 'day',
    limit = 10000,
    attribution = 'automatic')  
#print (data)

# # Загрузка данных из файла
# with open("metrika_responce.json", "r") as file:
#     data = json.load(file)

# Извлечение данных из JSON
metrics = data["data"]
dates = [interval[0] for interval in data["time_intervals"]]
columns = ["visits", "users", "goals", "conversion_rate"]

# Подготовка списка для записи
rows = []
for date_idx, date in enumerate(dates):
    for entry in metrics:
        dimension = entry["dimensions"][0]["name"]
        metric_values = [m[date_idx] for m in entry["metrics"]]
        row = {
            "date": date,
            "dimension": dimension,
            **dict(zip(columns, metric_values))
        }
        rows.append(row)

# Создание DataFrame для данных с разбиением по дням
df = pd.DataFrame(rows)

# Создание DataFrame для суммарных данных (totals)
totals = data["totals"]
total_rows = []
for date_idx, date in enumerate(dates):
    total_values = [totals[col_idx][date_idx] for col_idx in range(len(columns))]
    total_row = {
        "date": date,
        **dict(zip(columns, total_values))
    }
    total_rows.append(total_row)

df_totals = pd.DataFrame(total_rows)

# Вывод результатов
print(df)
print(df_totals)
