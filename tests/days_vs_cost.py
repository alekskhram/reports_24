import os
from api.yandex_api import YandexAdAPI
from dotenv import load_dotenv # https://github.com/theskumar/python-dotenv

load_dotenv()  # take environment variables
TOKEN = os.getenv('TOKEN_ELAMA')
CLIENT_LOGIN = 'e-17443839'

# Количество дней с расходом
body_days = {
    "params": {
        "SelectionCriteria": {
        },
        "FieldNames": ['Date', 'Cost'],
        "ReportName": 'Days_vs_Cost',
        "ReportType": "ACCOUNT_PERFORMANCE_REPORT",
        "DateRangeType": 'LAST_30_DAYS',
        "Format": "TSV",
        "IncludeVAT": "NO",
        "IncludeDiscount": "NO"
    }
}
# Создание экземпляра класса - клиента
y_client = YandexAdAPI(CLIENT_LOGIN, TOKEN)
# Дней с показами = длина индекса DF, возвращаемого функцией
data_vs_views = y_client.get_data_from_v5_reports(body_days)
# Дней с расходом может быть меньше. Показы !=расход.
# Поэтому в новый фрейм войдут только ненулевые дни. Обрезаем фрейм
frame_wout_null = data_vs_views.loc[data_vs_views['Cost'] != 0]

days_vs_views = len(data_vs_views.index)
days_vs_cost = len(frame_wout_null.index)

# суммарный расход за период
cost = data_vs_views['Cost'].sum()
# среднее арифметическое (средний расход)
# avg_cost = cost / days_vs_cost
avg_cost = frame_wout_null['Cost'].mean()
# медианное значение (средний медианный расход)
median_cost = frame_wout_null['Cost'].median()


print(y_client.get_data_from_v5_reports(body_days))
print('\n')
print(F'🤖  Дней с показами: {days_vs_views}')
print(F'🤖  Дней с расходом: {days_vs_cost}')
print(F'🤖  Весь расход за период: {cost:.2f}')
print(F'🤖  Средний арифметический расход за период: {avg_cost:.2f}')
print(F'🤖  Средний медианный расход за период: {median_cost:.2f}')
