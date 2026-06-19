import datetime
import os
import pandas as pd
from api.yandex_api import YandexAdAPI
from dotenv import load_dotenv # https://github.com/theskumar/python-dotenv
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.dates as matplotlib_dates  # Импорт для управления датами

# Pandas options
pd.set_option('display.max_columns', None)  # Выводить все колонки
pd.set_option('display.width', None)  # Выводить без переноса


load_dotenv()  # take environment variables
TOKEN = os.getenv('TOKEN_ELAMA')
#CLIENT_LOGIN = 'e-17430906'
CLIENT_LOGIN = 'e-17486046'

# Текущая дата - время
now = datetime.datetime.now()
# Определение текущих дат для функций и привязки в расчетах
today = datetime.date.today()  # сегодня
yesterday = today - datetime.timedelta(days=1)  # вчера

# Создание ДатаФрейма, заполняемого от вчера (end=yesterday) на глубину 30 дней (periods=90) с шагом день (freq='D')
# https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.date_range.html
# https://www.w3resource.com/pandas/date_range.php
interval_df_by_date = pd.date_range(end=yesterday, periods=30, freq='D')
# Теперь создается собственно фрейм с колонкой Date
df_date_interval = pd.DataFrame(interval_df_by_date)
df_date_interval.columns = ['Date']
df_date_interval['Date'] = df_date_interval['Date'].astype('str')
#df_date_interval['Date'] = pd.to_datetime(df_date_interval['Date'])




# Количество дней с расходом
body_days = {
    "params": {
        "SelectionCriteria": {
    #     "Filter": [{
    #         "Field": "AdNetworkType",
    #         "Operator": "EQUALS",
    #         "Values": ["SEARCH"],
    #         #"Values": ["AD_NETWORK"]
    # }],
        },
        "FieldNames": [
            'Date',
            'AdNetworkType',
            # 'CampaignType',
            # 'CampaignName',
            'Impressions',
            'WeightedImpressions',
            'Clicks',
            'Ctr',
            'Cost',
            'AvgCpc',
            'AvgEffectiveBid',
            'AvgImpressionPosition',
            'AvgTrafficVolume',
            'AvgClickPosition',

        ],
    #"Goals": ['3038985535', '339145442' ],
    "ReportName": 'REPORT_001',
    "ReportType": "CUSTOM_REPORT",
    "DateRangeType": 'LAST_30_DAYS',
    "Format": "TSV",
    "IncludeVAT": "YES",
    "IncludeDiscount": "NO"
    }
}
# Создание экземпляра класса - клиента
y_client = YandexAdAPI(CLIENT_LOGIN, TOKEN)
# Дней с показами = длина индекса DF, возвращаемого функцией
data_vs_views = y_client.get_data_from_v5_reports(body_days)
# Добавляем новую колонку
#data_vs_views['id_placement_date'] = data_vs_views['AdNetworkType'] + '_' + data_vs_views['Date']
# Дней с расходом может быть меньше. Показы !=расход.
# Поэтому в новый фрейм войдут только ненулевые дни. Обрезаем фрейм
frame_wout_null = data_vs_views.loc[data_vs_views['Cost'] != 0]


# Преобразование "--" значений фрейма к цифрам
# Заменяем сначала некорректные значения на числа или NaN (если нельзя на число)
data_vs_views[[
                'AvgCpc',
                'AvgEffectiveBid',
                'AvgImpressionPosition',
                'AvgTrafficVolume',
                'AvgClickPosition'
            ]] = data_vs_views[[
                'AvgCpc',
                'AvgEffectiveBid',
                'AvgImpressionPosition',
                'AvgTrafficVolume',
                'AvgClickPosition'
            ]].apply(pd.to_numeric, errors='coerce')
# Заменяем NaN на 0
data_vs_views[[
                'AvgCpc',
                'AvgEffectiveBid',
                'AvgImpressionPosition',
                'AvgTrafficVolume',
                'AvgClickPosition'
            ]] = data_vs_views[[
                'AvgCpc',
                'AvgEffectiveBid',
                'AvgImpressionPosition',
                'AvgTrafficVolume',
                'AvgClickPosition'
            ]].fillna(0)


days_vs_views = len(data_vs_views.index)
days_vs_cost = len(frame_wout_null.index)

# Создание файла с графиком
# data_vs_views[['Date','Clicks']].plot().figure.savefig('demo-file.png')

# суммарный расход за период
cost = data_vs_views['Cost'].sum()
# среднее арифметическое (средний расход)
# avg_cost = cost / days_vs_cost
avg_cost = frame_wout_null['Cost'].mean()
# медианное значение (средний медианный расход)
median_cost = frame_wout_null['Cost'].median()


# Фильтрация по AdNetworkType только поиска (или сетей)
search_filtered_df = data_vs_views[data_vs_views['AdNetworkType'] == 'SEARCH']
network_filtered_df = data_vs_views[data_vs_views['AdNetworkType'] == 'AD_NETWORK']

print('Только поиск...\n', search_filtered_df, '\n---\n')
print('Только сети...\n', network_filtered_df, '\n---\n')

# Объединение фрейма Поиска и РСЯ в один
# Преобразование колонки 'date' в формат datetime, если это еще не сделано
# network_filtered_df.loc[:, 'Date'] = pd.to_datetime(network_filtered_df['Date'])
# df_date_interval['Date'] = pd.to_datetime(df_date_interval['Date'])
merged_df_network = pd.merge(df_date_interval, network_filtered_df, on='Date', how='left').fillna(0)
merged_df_search = pd.merge(df_date_interval, search_filtered_df, on='Date', how='left').fillna(0)
print('Только сети все дни...\n', merged_df_network, '\n---\n')
print('Только поиск все дни...\n', merged_df_search, '\n---\n')



# Группировка (агрегация) по дате
aggregated_cost = data_vs_views.groupby('Date', as_index=False)['Cost'].sum()
# Новый фрейм со всеми датами и нулями, где нет данных
merged_df_aggregated_cost = pd.merge(df_date_interval, aggregated_cost, on='Date', how='left').fillna(0)
# Группировка (агрегация) по дате нескольким значениям с независимой формулой
aggregated_cpc = data_vs_views.groupby('Date', as_index=False).agg({
    'Cost': 'sum',  # Сумма
    'Clicks': 'sum', # Сумма
    #'AvgCpc': 'mean' # Среднее значение
})
# Добавляем столбец 'AvgCpc', вычисляя его по формуле: Cost / Clicks
aggregated_cpc['AvgCpc'] = (aggregated_cpc['Cost'] / aggregated_cpc['Clicks']).round(2)



#print(data_vs_views)
print(merged_df_aggregated_cost)
print(aggregated_cpc)
print(search_filtered_df['Cost'].sum().round(2))

data_vs_views.to_excel('data_vs_views.xlsx', index=False)  # index=False исключает сохранение индексов в файл
print('\n')
print(F'🤖  Дней с показами: {days_vs_views}')
print(F'🤖  Дней с расходом: {days_vs_cost}')
print(F'🤖  Весь расход за период: {cost:.2f}')
print(F'🤖  Средний арифметический расход за период: {avg_cost:.2f}')
print(F'🤖  Средний медианный расход за период: {median_cost:.2f}')


### Графики
# Преобразование столбца с датой в формат datetime
merged_df_aggregated_cost['Date'] = pd.to_datetime(merged_df_aggregated_cost['Date'])
merged_df_search['Date'] = pd.to_datetime(merged_df_search['Date'])
merged_df_network['Date'] = pd.to_datetime(merged_df_network['Date'])

# Настройка стиля seaborn (используем современный стиль "whitegrid")
sns.set_theme(style="whitegrid")

# Создание графика
plt.figure(figsize=(10, 6))
sns.lineplot(
    x='Date',
    y='Cost',
    data=merged_df_search,
    marker='o',
    linewidth=2.5,
    markersize=8,
    color='b',
    label='Стоимость'
)
sns.lineplot(
    x='Date',
    y='AvgCpc',
    data=merged_df_search,
    marker='o',
    linewidth=2.5,
    markersize=8,
    color='g',
    label='AvgCpc'
)

# Настройка оси X для отображения всех дат
ax = plt.gca()  # Получаем текущую ось (Axes)
ax.xaxis.set_major_locator(matplotlib_dates.DayLocator())  # Деления каждый день
ax.xaxis.set_major_formatter(matplotlib_dates.DateFormatter('%Y-%m-%d'))  # Формат даты

# Добавление заголовка и подписей
plt.title('Стоимость по дням', fontsize=14, pad=20)
plt.xlabel('Дата', fontsize=12, labelpad=10)
plt.ylabel('Стоимость', fontsize=12, labelpad=10)

# Настройка оси X (форматирование дат)
plt.xticks(rotation=45, fontsize=8)
plt.yticks(fontsize=12)

# Добавление легенды
plt.legend(fontsize=12)

# Улучшение layout
plt.tight_layout()

# Сохранение графика в файл
plt.savefig('cost_over_time_seaborn.png', dpi=300, bbox_inches='tight')

# Вывод графика на экран
plt.show()