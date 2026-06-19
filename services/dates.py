import datetime

# Текущая дата - время
now = datetime.datetime.now()
# Определение текущих дат для функций и привязки в расчетах
today = datetime.date.today()  # сегодня
yesterday = today - datetime.timedelta(days=1)  # вчера