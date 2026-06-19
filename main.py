import os

import numpy as np
import pandas as pd
from dotenv import load_dotenv

from api.yandex_api import YandexAdAPI, YandexMetrikaAPI
from services.read_from_db import read_clients
from api import req_bodies
from services.dates import today, yesterday
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.dates as matplotlib_dates  # Импорт для управления датами

load_dotenv()  # take environment variables

# Включение адаптации поведения под будущие версии pandas
pd.set_option('future.no_silent_downcasting', True)
pd.set_option('display.max_columns', None)  # Выводить все колонки
pd.set_option('display.width', None)  # Выводить без переноса

# Определяем путь к текущему файлу
current_dir = os.path.dirname(os.path.abspath(__file__))
# Переходим на уровень выше (корень проекта)
project_dir = os.path.dirname(current_dir)

# Создание ДатаФрейма, заполняемого от вчера (end=yesterday) на глубину 30 дней (periods=30) с шагом день (freq='D')
# https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.date_range.html
# https://www.w3resource.com/pandas/date_range.php
interval_df_by_date = pd.date_range(end=yesterday, periods=30, freq='D')
# Теперь создается собственно фрейм с колонкой Date и перевод ее в строку
df_date_interval = pd.DataFrame(interval_df_by_date)
df_date_interval.columns = ['Date']
df_date_interval['Date'] = df_date_interval['Date'].astype('str')

period = 30

clients = read_clients()
active_clients_ids = []
print("Действующие клиенты...")
for client in read_clients():
    if client['is_active']:
        active_clients_ids.append(client['id'])
        print(f'ID: {client['id']}, Name: {client["name"]}')

def choose_client():
    """
    Выбор клиента для получения данных
    :return: {'login': cl_login, 'token': cl_token}
    """
    client_id = input('Введите id клиента... \n')
    cl_token_type: str = ''
    cl_name: str = ''
    cl_login: str = ''
    cl_token: str = ''
    cl_metrika_id: str = ''
    for c in clients:
        if c['id'] == client_id:
            print(f'ID: {c["id"]}, Name: {c["name"]}, Token: {c["token_yandex"]}')
            cl_token_type = c['token_yandex']
            cl_name = c["name"]
            cl_login = c["yd_login"]
            cl_token = os.getenv(cl_token_type)
            cl_metrika_id = c["ym_id"]
            break
    if cl_token_type:
        print(f'Клиент найден, token: {cl_token_type}, Name: {cl_name}')
    else:
        print('Клиент не найден')
        exit()
    return {'login': cl_login, 'token': cl_token, 'metrica_id': cl_metrika_id, 'id': client_id, 'name': cl_name}

def get_direct_df(cl, body):
    """
    :param body: тело запроса, содержащее его параметры
    :param cl: {'login': cl_login, 'token': cl_token}
    :return: direct_full_df
    """
    client_direct = YandexAdAPI(cl['login'], cl['token'])
    # Получаем данные
    direct_full_df = client_direct.get_data_from_v5_reports(body)
    # Заменяем все значения "--" на 0
    direct_full_df.replace('--', 0, inplace=True)
    return direct_full_df

def get_metrika_df(cl):
    """
    :param cl: объект {'login': cl_login, 'token': cl_token, 'metrica_id': cl_metrika_id}
    :return: Список DataFrame [metrica_df, metrica_df_totals]
    """
    client_metrika = YandexMetrikaAPI(cl['token'], cl['metrica_id'])
    metriks = 'ym:s:visits, ym:s:users, ym:s:favoriteGoalsReaches, ym:s:favoriteGoalsConversionRate'
    dimensions = 'ym:s:automaticDirectPlatformType'
    date_interval = ('30daysAgo', 'yesterday')
    data = client_metrika.get_data_by_time(
        metriks,
        dimensions,
        date_interval,
        group='day',
        limit=10000,
        attribution='automatic',
        #timezone = "+03:00",
        )
    # Извлечение данных из JSON
    metrics_ = data["data"]
    dates_ = [interval[0] for interval in data["time_intervals"]]
    columns_ = ["visits", "users", "goals", "conversion_rate"]

    # Создание DataFrame для данных с разбиением по дням
    rows = []
    for date_idx, date in enumerate(dates_):
        for entry in metrics_:
            dimension = entry["dimensions"][0]["name"]
            metric_values = [m[date_idx] for m in entry["metrics"]]
            row = {
                "date": date,
                "dimension": dimension,
                **dict(zip(columns_, metric_values))
            }
            rows.append(row)
    metrica_df = pd.DataFrame(rows)

    # Создание DataFrame для суммарных данных (totals)
    totals = data["totals"]
    total_rows = []
    for date_idx, date in enumerate(dates_):
        total_values = [totals[col_idx][date_idx] for col_idx in range(len(columns_))]
        total_row = {
            "date": date,
            **dict(zip(columns_, total_values))
        }
        total_rows.append(total_row)
    metrica_df_totals = pd.DataFrame(total_rows)

    return [metrica_df, metrica_df_totals]

def merge_df_left(df_left, df_right, on_column='Date'):
    """
    :param df_left: Фрейм, к которому присоединяются данные
    :param df_right: Фрейм с данными, который присоединяется
    :param on_column: Колонка, по которой присоединяются данные
    :return: merged_df Объединенный фрейм
    """
    if df_left is None or df_right is None:
        return None
    merged_df = pd.merge(df_left, df_right, on=on_column, how='left').fillna(0).infer_objects(copy=False)
    return merged_df

def make_graf(cid:str, data:str, label:str, title:str, df_all, df_search, df_networks):
    """
    На вход подается фрейм, первая колонка которого - дата ('Date')
    :param df_networks:
    :param df_search:
    :param df_all:
    :param cid: ID клиент
    :param title: Название графика
    :param label: Имя для метки
    :param data: Данные (Имя колонки фрейма) для графика
    :return: путь к сохраненному файлу
    """

    # Настройка стиля seaborn (используем современный стиль "whitegrid")
    sns.set_theme(style="whitegrid")

    # Создание графика
    plt.figure(figsize=(16, 9),)
    if not df_all.empty:
        df_all['Date'] = pd.to_datetime(df_all['Date']) # Преобразование столбца с датой в формат datetime
        sns.lineplot(
            x='Date',
            y=data,
            data=df_all,
            marker='o',
            linewidth=2.5,
            markersize=8,
            color='k',
            label=label+' общий',
        )
    if not df_search.empty:
        df_search['Date'] = pd.to_datetime(df_search['Date']) # Преобразование столбца с датой в формат datetime
        sns.lineplot(
            x='Date',
            y=data,
            data=df_search,
            marker='o',
            linewidth=2.5,
            markersize=8,
            color='b',
            label=label + ' поиск',
        )
    if not df_networks.empty:
        df_networks['Date'] = pd.to_datetime(df_networks['Date']) # Преобразование столбца с датой в формат datetime
        sns.lineplot(
        x='Date',
        y=data,
        data=df_networks,
        marker='o',
        linewidth=2.5,
        markersize=8,
        color='g',
        label=label + ' сети',
        )
    # Настройка оси X для отображения всех дат
    ax = plt.gca()  # Получаем текущую ось (Axes)
    ax.xaxis.set_major_locator(matplotlib_dates.DayLocator())  # Деления каждый день
    ax.xaxis.set_major_formatter(matplotlib_dates.DateFormatter('%Y-%m-%d'))  # Формат даты
    # Добавление заголовка и подписей
    plt.title(title, fontsize=14, pad=20)
    plt.xlabel('Дата', fontsize=12, labelpad=10)
    plt.ylabel(label, fontsize=12, labelpad=10)
    # Настройка оси X (форматирование дат)
    plt.xticks(rotation=45, fontsize=8)
    plt.yticks(fontsize=12)
    # Добавление легенды
    plt.legend(fontsize=12)
    # Улучшение layout
    plt.tight_layout()
    # Сохранение графика в файл
    filename = f'{cid}-{title}.png'
    plt.savefig(os.path.join(current_dir, 'reports', filename), dpi=300, bbox_inches='tight')
    print(f'График {title} сохранен в {os.path.join(current_dir, 'reports', filename)}')
    return os.path.join(current_dir, 'reports', filename)

# Функция для рисования графиков
def plot_metrics(dfs, labels, colors, cid:str, columns_to_plot=None, titles=None):
    """
    Построение графиков по указанным колонкам.

    :param cid: Client ID
    :param titles: Заголовки графиков.
    :param dfs: Список DataFrame для анализа.
    :param labels: Названия линий.
    :param colors: Цвета линий.
    :param columns_to_plot: Список колонок для построения графиков.
                            Если None, используются все колонки, кроме 'Date'.
    """

    # Устанавливаем тему
    sns.set_theme(style="whitegrid")

    if not columns_to_plot:
        # Если список не указан, используем все колонки, кроме 'Date'
        columns_to_plot = list(set(dfs[0].columns) - {"Date"})

    num_columns = len(columns_to_plot)
    rows = (num_columns + 2) // 3  # Определяем количество строк для сетки
    fig, axes = plt.subplots(rows, 3, figsize=(20, 5 * rows), sharex=True)
    axes = axes.flatten()  # Разглаживаем массив осей

    # Если пользовательские заголовки не указаны или недостаточно, используем названия колонок
    if titles is None or len(titles) < num_columns:
        titles = columns_to_plot

    for i, column in enumerate(columns_to_plot):
        if i >= len(axes):
            break
        ax = axes[i]
        for idx, (df, label, color) in enumerate(zip(dfs, labels, colors)):
            sns.lineplot(
                ax=ax,
                x=pd.to_datetime(df["Date"]),
                y=df[column],
                label=label,
                marker="o",
                color=color,
            )
            # Отображаем значения только для ключевых точек (каждые 3 дней)
            for j, (x, y) in enumerate(zip(pd.to_datetime(df["Date"]), df[column])):
                if j % 3 == 0:  # Показываем значение только для каждого 3-го дня
                    try:
                        # Преобразуем y в число, если это возможно
                        y_value = float(y)
                    except ValueError:
                        # Если преобразование невозможно, используем 0 или оставляем пустым
                        y_value = 0  # Можно также использовать пустую строку ''
                    jitter_days = int(np.random.uniform(-0.1, 0.1) * 24)  # Jitter в часах
                    ax.text(
                        x + pd.Timedelta(hours=jitter_days),
                        y_value,
                        f"{y_value:.0f}",
                        fontsize=7,
                        ha='center',
                        va='bottom',
                        color=color,
                    )
            # Добавляем линию среднего и тренда для первого датафрейма
            if idx == 0:  # Только для первого DataFrame
                df = dfs[0]
                mean_value = df[column].mean()
                ax.axhline(mean_value, color="#E3B6F4", linestyle="--", label="Среднее")  # Линия среднего

        # Используем пользовательский заголовок или название колонки
        ax.set_title(titles[i], fontsize=12)
        ax.set_xlabel("Дата", fontsize=10)
        ax.set_ylabel("Значение", fontsize=10)
        ax.legend(fontsize=8)
        ax.grid(True)

        # Наклон подписей дат на оси X
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right', fontsize=8)

    # Скрываем пустые подграфики
    for j in range(len(columns_to_plot), len(axes)):
        axes[j].axis("off")

    plt.tight_layout()
    # Сохранение графика в файл
    filename = f'{cid}-graph.png'
    plt.savefig(os.path.join(current_dir, 'reports', filename), dpi=300, bbox_inches='tight')
    print(f'График сохранен в {os.path.join(current_dir, 'reports', filename)}')
    plt.show()
    return os.path.join(current_dir, 'reports', filename)

def validate_data(dfs, columns_to_plot):
    """
    Проверка типов данных в DataFrame.
    :param dfs: Список DataFrame.
    :param columns_to_plot: Список колонок для анализа.
    """
    for df in dfs:
        if 'Date' in df.columns and not pd.api.types.is_datetime64_any_dtype(df['Date']):
            print("Колонка Date не является datetime. Преобразуем...")
            df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

        for column in columns_to_plot:
            if column in df.columns and pd.api.types.is_numeric_dtype(df[column]):
                df[column] = pd.to_numeric(df[column], errors='coerce').fillna(0)
            elif column in df.columns:
                print(f"Колонка {column} содержит нечисловые данные. Проверьте данные.")

if __name__ == '__main__':
    client_params = choose_client()
    full_df = get_direct_df(client_params, req_bodies.body_30_days)
    print (full_df)
    # Заменяем значения всех строк колонки AvgTrafficVolume с 100 на 0,
    # если значение в колонке AdNetworkType == 'AD_NETWORK'
    # чтобы впоследствии не суммировать 100% объем с поисковым (для графиков)
    full_df.loc[full_df['AdNetworkType'] == 'AD_NETWORK', 'AvgTrafficVolume'] = 0
    # Создаем суммарный фрейм без колонок, которые мешают агрегации по дате (строки)
    full_df_dropped  = full_df.drop(['AdNetworkType'], axis=1)
    # Переводим все колонки, кроме 'Date', в тип float
    columns_to_convert = full_df_dropped.columns.drop('Date')  # Все колонки, кроме 'Date'
    full_df_dropped[columns_to_convert] = full_df_dropped[columns_to_convert].astype(float)
    # Группировка (агрегация) по дате
    full_df_by_date = full_df_dropped.groupby('Date', as_index=False).sum()
    # Количество дней из 30-ти, в которые работала реклама
    days_vs_impressions_all = len(full_df_by_date.index)
    #print('Количество дней из 30-ти, в которые работала реклама:', days_vs_impressions_all)
    # Собираем полный итоговый по всем датам
    full_df_all_dates = merge_df_left(df_date_interval, full_df_by_date)
    full_df_all_dates['AvgCpc'] = (
        (full_df_all_dates['Cost'] / full_df_all_dates['Clicks']).replace(float('nan'), 0).round(2))




    # Фильтрация по AdNetworkType только поиска
    search_df = full_df[full_df['AdNetworkType'] == 'SEARCH']
    days_vs_impressions_search = len(search_df.index) # Количество дней из 30-ти, в которые работала поиск
    search_df_all_dates = merge_df_left(df_date_interval, search_df)
    # Заменяем значения, которые не равны 'SEARCH' в колонке AdNetworkType (после слияния могут быть нули)
    search_df_all_dates['AdNetworkType'] = search_df_all_dates['AdNetworkType'].astype(str)
    search_df_all_dates.loc[search_df_all_dates['AdNetworkType'] != 'SEARCH', 'AdNetworkType'] = 'SEARCH'

    # Фильтрация по AdNetworkType только сетей
    network_df = full_df[full_df['AdNetworkType'] == 'AD_NETWORK']
    days_vs_impressions_network = len(network_df.index) # Количество дней из 30-ти, в которые работала сети
    network_df_all_dates = merge_df_left(df_date_interval, network_df)
    # Заменяем значения, которые не равны 'AD_NETWORK' в колонке AdNetworkType (после слияния могут быть нули)
    network_df_all_dates['AdNetworkType'] = network_df_all_dates['AdNetworkType'].astype(str)
    network_df_all_dates.loc[network_df_all_dates['AdNetworkType'] != 'AD_NETWORK', 'AdNetworkType'] = 'AD_NETWORK'
    # Заменяем в сетях объем трафика 100 на нули, чтобы не искажать графики поиска
    # network_df_all_dates.loc[network_df_all_dates['AvgTrafficVolume'] == 100, 'AvgTrafficVolume'] = 0

    # Вывод ---
    # print('СУММАРНЫЙ...\n', full_df_all_dates, '\n---\n')
    # print('Только поиск...\n', search_df_all_dates, '\n---\n')
    # print('Только сети...\n', network_df_all_dates, '\n---\n')

    # Метрика
    metrica_dfs = get_metrika_df(client_params)
    metrica_places = metrica_dfs[0]
    # Переименование колонки для последующего соединения фреймов
    metrica_places = metrica_places.rename(columns={'date': 'Date'})
    metrica_search = metrica_places[metrica_places['dimension'] == 'Search']
    metrica_network = metrica_places[metrica_places['dimension'] == 'Networks']
    metrica_totals = metrica_dfs[1]
    # Переименование колонки для последующего соединения фреймов
    metrica_totals = metrica_totals.rename(columns={'date': 'Date'})

    # Вывод ---
    # print('Метрика Поиск...\n', metrica_search, '\n---\n')
    # print('Метрика Сети...\n', metrica_network, '\n---\n')
    # print('Метрика totals...\n', metrica_totals, '\n---\n')

    # Собираем суммарные фреймы
    result_all_df = pd.merge(full_df_all_dates, metrica_totals, on='Date', how='outer')
    result_search_df = pd.merge(search_df_all_dates, metrica_search, on='Date', how='outer')
    result_network_df = pd.merge(network_df_all_dates, metrica_network, on='Date', how='outer')

    # Имена колонок фреймов
    #  Date  Impressions  WeightedImpressions
    #  Clicks    Ctr     Cost  AvgCpc  AvgEffectiveBid
    #  AvgImpressionPosition  AvgTrafficVolume  AvgClickPosition
    #  visits  users  goals  conversion_rate
    # Список числовых колонок
    numeric_columns = ['Impressions',
                       'WeightedImpressions',
                       'Clicks', 'Ctr', 'Cost', 'AvgCpc',
                       'AvgEffectiveBid', 'AvgImpressionPosition',
                       'AvgTrafficVolume', 'AvgClickPosition',
                       'visits', 'users', 'goals', 'conversion_rate']
    # Преобразуем все числовые колонки в float, игнорируя ошибки
    for col in numeric_columns:
        if col in result_all_df.columns:
            result_all_df[col] = pd.to_numeric(result_all_df[col], errors='coerce').fillna(0)
    for col in numeric_columns:
        if col in result_search_df.columns:
            result_search_df[col] = pd.to_numeric(result_search_df[col], errors='coerce').fillna(0)
    for col in numeric_columns:
        if col in result_network_df.columns:
            result_network_df[col] = pd.to_numeric(result_network_df[col], errors='coerce').fillna(0)



    # Вывод ---
    print('Результат Суммарный...\n', result_all_df, '\n---\n')
    print('Результат Поиск...\n', result_search_df, '\n---\n')
    print('Результат Сети...\n', result_network_df, '\n---\n')

    # Данные за вчера:
    # Получение строки по дате
    yesterday_str = str(yesterday)
    result_all_row = result_all_df[result_all_df['Date'] == yesterday_str]
    search_yesterday_row = result_search_df.loc[result_search_df['Date'] == yesterday_str]
    network_yesterday_row = result_network_df.loc[result_network_df['Date'] == yesterday_str]
    print('Данные за вчера Поиск...\n', search_yesterday_row, '\n---\n')
    print('Данные за вчера Сети...\n', network_yesterday_row, '\n---\n')

    # Имена колонок фреймов
    #  Date  Impressions  WeightedImpressions
    #  Clicks    Ctr     Cost  AvgCpc  AvgEffectiveBid
    #  AvgImpressionPosition  AvgTrafficVolume  AvgClickPosition
    #  visits  users  goals  conversion_rate

    # Блоки расчетных значений ---

    # Вычисляем все данные за 30 дней Поиск:
    search_total_cost = result_search_df['Cost'].sum().round(2) # Суммарно расход за 30 дней Поиск
    search_total_clicks = int(result_search_df['Clicks'].sum()) # Количество кликов за 30 дней
    if search_total_clicks == 0:
        search_total_avg_cpc = 0
    else:
        search_total_avg_cpc = round(search_total_cost / search_total_clicks, 2) # Средняя цена за клик за 30 дней
    if days_vs_impressions_search == 0:
        search_total_avg_cost = 0
    else:
        search_total_avg_cost = round(search_total_cost / days_vs_impressions_search, 2) # Средний расход за 30 дней
    search_total_mean_cost = result_search_df['Cost'].mean().round(2) # Средний арифметический расход за 30 дней
    search_total_median_cost = result_search_df['Cost'].median().round(2) # Средний медианный расход за 30 дней
    if days_vs_impressions_search == 0:
        search_total_avg_clicks = 0
    else:
        search_total_avg_clicks = int(search_total_clicks / days_vs_impressions_search)  # Средний объем кликов за 30 дней
    search_total_mean_clicks = int(result_search_df['Clicks'].mean()) # Средний арифметический объем кликов за 30 дней
    search_total_median_clicks = int(result_search_df['Clicks'].median()) # Средний медианный объем кликов за 30 дней
    search_total_metrica_fav_conversions = int(result_search_df['goals'].sum()) # Суммарное количество конверсий 30 дней поиск
    search_total_metrica_fav_conversions_per_day = round(search_total_metrica_fav_conversions / days_vs_impressions_search, 2)  # Среднее количество конверсий по избранным целям в день за 30 дней сети
    if search_total_clicks == 0:
        search_fav_conversions_rate = 0
    else:
        search_fav_conversions_rate = round((search_total_metrica_fav_conversions / search_total_clicks) * 100, 2) # Коэффициент конверсий 30 дней поиск
    search_total_mean_metrica_fav_conversions = int(result_search_df['goals'].mean()) # Средний арифметический количество конверсий 30 дней поиск
    if search_total_metrica_fav_conversions == 0:
        search_total_fav_conversion_cost = 0
    else:
        search_total_fav_conversion_cost = round(search_total_cost / search_total_metrica_fav_conversions, 2) # Средняя цена конверсии 30 дней поиск
    yesterday_search_cost = search_yesterday_row.iloc[0]['Cost'] # Суммарный расход за вчера поиск
    yesterday_search_clicks = int(search_yesterday_row.iloc[0]['Clicks']) # Клики за вчера поиск
    yesterday_search_fav_conversions = search_yesterday_row.iloc[0]['goals'].round(2)  # Конверсии за вчера поиск
    yesterday_search_conversion_rate = search_yesterday_row.iloc[0]['conversion_rate'].round(2) # Коэффициент конверсий за вчера поиск
    if yesterday_search_fav_conversions == 0:
        yesterday_search_conversion_cost = 0
    else:
        yesterday_search_conversion_cost = round(yesterday_search_cost / yesterday_search_fav_conversions, 2)  # Средняя цена конверсии за вчера поиск

    # Вычисляем все данные за 30 дней Сети:
    network_total_cost = result_network_df['Cost'].sum().round(2)  # Суммарно расход за 30 дней Сети
    network_total_clicks = int(result_network_df['Clicks'].sum())  # Количество кликов за 30 дней
    if network_total_clicks == 0:
        network_total_avg_cpc = 0
    else:
        network_total_avg_cpc = round(network_total_cost / network_total_clicks, 2)  # Средняя цена за клик за 30 дней сети
    if days_vs_impressions_network == 0:
        network_total_avg_cost = 0
    else:
        network_total_avg_cost = round(network_total_cost / days_vs_impressions_network, 2)  # Средний расход за 30 дней сети
    network_total_mean_cost = result_network_df['Cost'].mean().round(2)  # Средний арифметический расход за 30 дней сети
    network_total_median_cost = result_network_df['Cost'].median().round(2)  # Средний медианный расход за 30 дней сети
    if days_vs_impressions_network == 0:
        network_total_avg_clicks = 0
    else:
        network_total_avg_clicks = int(network_total_clicks / days_vs_impressions_network)  # Средний объем кликов за 30 дней сети
    network_total_mean_clicks = int(result_network_df['Clicks'].mean()) # Средний арифметический объем кликов за 30 дней сети
    network_total_median_clicks = int(result_network_df['Clicks'].median())  # Средний медианный объем кликов за 30 дней сети
    network_total_metrica_fav_conversions = int(result_network_df['goals'].sum()) # Суммарное количество конверсий 30 дней сети
    if days_vs_impressions_network == 0:
        network_total_metrica_fav_conversions_per_day = 0
    else:
        network_total_metrica_fav_conversions_per_day = round(network_total_metrica_fav_conversions / days_vs_impressions_network, 2)  # Среднее количество конверсий по избранным целям в день за 30 дней сети
    if network_total_clicks == 0:
        network_fav_conversions_rate = 0
    else:
        network_fav_conversions_rate = round((network_total_metrica_fav_conversions / network_total_clicks) * 100, 2) # Коэффициент конверсий 30 дней сети
    network_total_mean_metrica_fav_conversions = int(result_network_df['goals'].mean()) # Средний арифметический количество конверсий 30 дней сети
    if network_total_metrica_fav_conversions == 0:
        network_total_fav_conversion_cost = 0
    else:
        network_total_fav_conversion_cost = round(network_total_cost / network_total_metrica_fav_conversions, 2)  # Средняя цена конверсии 30 дней сети
    yesterday_network_cost = network_yesterday_row.iloc[0]['Cost'].round(2)  # Расход за вчера сети
    yesterday_network_clicks = int(network_yesterday_row.iloc[0]['Clicks'])  # Клики за вчера сети
    yesterday_network_fav_conversions = network_yesterday_row.iloc[0]['goals'].round(2)  # Конверсии за вчера сети
    yesterday_network_conversion_rate = network_yesterday_row.iloc[0]['conversion_rate'].round(2)  # Коэффициент конверсий за вчера сети
    if yesterday_network_fav_conversions == 0:
        yesterday_network_conversion_cost = 0
    else:
        yesterday_network_conversion_cost = round(yesterday_network_cost / yesterday_network_fav_conversions, 2) # Средняя цена конверсии за вчера сети

   # Вычисляем данные суммарно:
    all_total_cost = result_all_df['Cost'].sum().round(2) # Суммарно расход за 30 дней
    all_total_clicks = int(result_all_df['Clicks'].sum()) # Количество кликов за 30 дней
    all_total_avg_cpc = round(all_total_cost / all_total_clicks, 2) # Средняя цена за клик за 30 дней
    all_total_avg_cost = round(all_total_cost / days_vs_impressions_all, 2) # Средний расход за 30 дней
    all_total_mean_cost = result_all_df['Cost'].mean().round(2) # Средний арифметический расход за 30 дней
    all_total_median_cost = result_all_df['Cost'].median().round(2) # Средний медианный расход за 30 дней
    all_total_avg_clicks = int(all_total_clicks / days_vs_impressions_all) # Средний объем кликов за 30 дней
    all_total_mean_clicks = int(result_all_df['Clicks'].mean()) # Средний арифметический объем кликов за 30 дней
    all_total_median_clicks = int(result_all_df['Clicks'].median()) # Средний медианный объем кликов за 30 дней
    all_total_metrica_fav_conversions = int(result_all_df['goals'].sum()) # Суммарное количество конверсий 30 дней
    all_total_metrica_fav_conversions_per_day = round(all_total_metrica_fav_conversions / days_vs_impressions_all, 2) # Среднее количество конверсий по избранным целям в день за 30 дней
    all_fav_conversions_rate = round((all_total_metrica_fav_conversions / all_total_clicks) * 100, 2) # Коэффициент конверсий 30 дней
    all_total_mean_metrica_fav_conversions = int(result_all_df['goals'].mean()) # Средний арифметический количество конверсий 30 дней
    if all_total_metrica_fav_conversions == 0:
        all_total_fav_conversion_cost = 0
    else:
        all_total_fav_conversion_cost = round(all_total_cost / all_total_metrica_fav_conversions, 2) # Средняя цена конверсии 30 дней
    yesterday_all_cost = result_all_row.iloc[0]['Cost'].round(2) # Суммарно расход за 30 дней
    yesterday_all_clicks = int(result_all_row.iloc[0]['Clicks']) # Количество кликов за 30 дней
    yesterday_all_fav_conversions = result_all_row.iloc[0]['goals'].round(2) # Конверсии за 30 дней
    yesterday_all_conversion_rate = result_all_row.iloc[0]['conversion_rate'].round(2) # Коэффициент конверсий за 30 дней
    if yesterday_all_fav_conversions == 0:
        yesterday_all_conversion_cost = 0
    else:
        yesterday_all_conversion_cost = round(yesterday_all_cost / yesterday_all_fav_conversions,2)  # Средняя цена конверсии за вчера всего

    # Выводим все вычисленные значения:
    print(f'Поиск. Расход за {period} дней: \t {search_total_cost:.2f} ₽')
    print(f'Поиск. Количество кликов за {period} дней: \t {search_total_clicks}')
    print(f'Поиск. Средняя цена за клик за {period} дней: \t {search_total_avg_cpc:.2f} ₽')
    print(f'Поиск. Средний расход за {period} дней: \t {search_total_avg_cost:.2f} ₽')
    print(f'Поиск. Средний арифметический расход за {period} дней: \t {search_total_mean_cost:.2f} ₽')
    print(f'Поиск. Средний медианный расход за {period} дней: \t {search_total_median_cost:.2f} ₽')
    print(f'Поиск. Средний объем кликов в день, за {period} дней: \t {search_total_avg_clicks}')
    print(f'Поиск. Средний арифметический объем кликов в день, за {period} дней: \t {search_total_mean_clicks}')
    print(f'Поиск. Средний медианный объем кликов в день, за {period} дней: \t {search_total_median_clicks}')
    print(f'Поиск. Достижение избранных целей за {period} дней: \t {search_total_metrica_fav_conversions}')
    print(f'Поиск. Среднее количество достижений избранных целей в день, за {period} дней: \t {search_total_metrica_fav_conversions_per_day}')
    print(f'Поиск. Коэффициент конверсии по избранным целям за {period} дней: \t {search_fav_conversions_rate:.2f}%')
    print(f'Поиск. Среднее арифметическое конверсий за {period} дней: \t {search_total_mean_metrica_fav_conversions:.2f}')
    print(f'Поиск. Средняя цена конверсии за {period} дней: \t {search_total_fav_conversion_cost:.2f} ₽')
    print(f'Поиск. Расход за вчера: \t {yesterday_search_cost:.2f} ₽')
    print(f'Поиск. Клики за вчера: \t {yesterday_search_clicks}')
    print(f'Поиск. Конверсии за вчера: \t {yesterday_search_fav_conversions}')
    print(f'Поиск. Коэффициент конверсии за вчера: \t {yesterday_search_conversion_rate:.2f}%')
    print(f'Поиск. Средняя цена конверсии за вчера: \t {yesterday_search_conversion_cost:.2f} ₽')
    print('\n --- \n')
    print(f'Сети. Расход за {period} дней: \t {network_total_cost:.2f} ₽')
    print(f'Сети. Количество кликов за {period} дней: \t {network_total_clicks}')
    print(f'Сети. Средняя цена за клик за {period} дней: \t {network_total_avg_cpc:.2f} ₽')
    print(f'Сети. Средний расход за {period} дней: \t {network_total_avg_cost:.2f} ₽')
    print(f'Сети. Средний арифметический расход за {period} дней: \t {network_total_mean_cost:.2f} ₽')
    print(f'Сети. Средний медианный расход за {period} дней: \t {network_total_median_cost:.2f} ₽')
    print(f'Сети. Средний объем кликов в день, за {period} дней: \t {network_total_avg_clicks}')
    print(f'Сети. Средний арифметический объем кликов в день, за {period} дней: \t {network_total_mean_clicks}')
    print(f'Сети. Средний медианный объем кликов в день, за {period} дней: \t {network_total_median_clicks}')
    print(f'Сети. Достижение избранных целей за {period} дней: \t {network_total_metrica_fav_conversions}')
    print(f'Сети. Среднее количество достижений избранных целей в день, за {period} дней: \t {network_total_metrica_fav_conversions_per_day}')
    print(f'Сети. Коэффициент конверсии по избранным целям за {period} дней: \t {network_fav_conversions_rate:.2f}%')
    print(f'Сети. Среднее арифметическое конверсий в день, за {period} дней: \t {network_total_mean_metrica_fav_conversions:.2f}')
    print(f'Сети. Средняя цена конверсии за {period} дней: \t {network_total_fav_conversion_cost:.2f} ₽')
    print(f'Сети. Расход за вчера: \t {yesterday_network_cost:.2f} ₽')
    print(f'Сети. Клики за вчера: \t {yesterday_network_clicks}')
    print(f'Сети. Конверсии за вчера: \t {yesterday_network_fav_conversions}')
    print(f'Сети. Коэффициент конверсий за вчера: \t {yesterday_network_conversion_rate:.2f}%')
    print(f'Сети. Средняя цена конверсии за вчера: \t {yesterday_network_conversion_cost:.2f} ₽')
    print('\n --- \n')
    print(f'Общий. Расход за {period} дней: \t {all_total_cost:.2f} ₽')
    print(f'Общий. Количество кликов за {period} дней: \t {all_total_clicks}')
    print(f'Общий. Средняя цена за клик за {period} дней: \t {all_total_avg_cpc:.2f} ₽')
    print(f'Общий. Средний расход в день, за {period} дней: \t {all_total_avg_cost:.2f} ₽')
    print(f'Общий. Средний арифметический расход в день, за {period} дней: \t {all_total_mean_cost:.2f} ₽')
    print(f'Общий. Средний медианный расход в день, за {period} дней: \t {all_total_median_cost:.2f} ₽')
    print(f'Общий. Средний объем кликов в день, за {period} дней: \t {all_total_avg_clicks}')
    print(f'Общий. Средний арифметический объем кликов в день, за {period} дней: \t {all_total_mean_clicks}')
    print(f'Общий. Средний медианный объем кликов в день, за {period} дней: \t {all_total_median_clicks}')
    print(f'Общий. Достижение избранных целей за {period} дней: \t {all_total_metrica_fav_conversions}')
    print(f'Общий. Среднее количество достижений избранных целей в день, за {period} дней: \t {all_total_metrica_fav_conversions_per_day}')
    print(f'Общий. Коэффициент конверсии по избранным целям за {period} дней: \t {all_fav_conversions_rate:.2f}%')
    print(f'Общий. Среднее арифметическое конверсий в день, за {period} дней: \t {all_total_mean_metrica_fav_conversions}')
    print(f'Общий. Средняя цена конверсии за {period} дней: \t {all_total_fav_conversion_cost:.2f} ₽')
    print(f'Общий. Расход за вчера: \t {yesterday_all_cost:.2f} ₽')
    print(f'Общий. Клики за вчера: \t {yesterday_all_clicks}')
    print(f'Общий. Конверсии за вчера по(кол-во): \t {yesterday_all_fav_conversions}')
    print(f'Общий. Коэффициент конверсий за вчера: \t {yesterday_all_conversion_rate:.2f}%')
    print(f'Общий. Средняя цена конверсии за вчера: \t {yesterday_all_conversion_cost:.2f} ₽')
    print('\n --- \n')

    print(f'Расход вчера в Общий: {result_all_row.iloc[0]['Cost']:.2f}')
    print(f'Расход вчера в Поиске: {search_yesterday_row.iloc[0]['Cost']:.2f}')
    print(f'Расход вчера в Сетях: {network_yesterday_row.iloc[0]['Cost']:.2f}')



    # # Построение графиков и сохранение путей к картинкам с ними
    # graf_cost_path = make_graf(client_params['id'],
    #                   'Cost', 'Расход', ('Расход_по_дням_' + client_params['name']),
    #                 result_all_df, result_search_df, result_network_df)
    # graf_clicks_path = make_graf(client_params['id'],
    #                   'Clicks', 'Клики', ('Клики_по_дням_' + client_params['name']),
    #                 result_all_df, result_search_df, result_network_df)
    # graf_conversions_path = make_graf(client_params['id'],
    #                   'goals', 'Конверсии', ('Конверсии_по_дням_' + client_params['name']),
    #                 result_all_df, result_search_df, result_network_df)
    # graf_avg_cpc_path = make_graf(client_params['id'],
    #                   'AvgCpc', 'Ср. CPC', ('Ср_СРС_по_дням_' + client_params['name']),
    #                   result_all_df, result_search_df, result_network_df)
    # graf_avg_imp_pos_path = make_graf(client_params['id'],
    #                   'AvgImpressionPosition', 'Ср. поз. поиск', ('Ср_поз_по_дням_' + client_params['name']),
    #                                   pd.DataFrame(), result_search_df, pd.DataFrame())

    # Список DataFrame для анализа
    dataframes = [result_all_df, result_search_df, result_network_df]

    # Настройка названий и цветов для каждой линии
    line_labels = ["Общий", "Поиск", "Сети"]
    line_colors = ["#222222", "#87C99C", "#6495ED"]  # Синий, зеленый, оранжевый "#6495ED", "#FFA07A"

    # Расширенная палитра (на случай замены)
    full_palette = {
        "black": "#222222",
        "red": "#E74C3C",
        "yellow": "#F7DC6F",

    }

    # Имена колонок фреймов
    #  Date  Impressions  WeightedImpressions
    #  Clicks    Ctr     Cost  AvgCpc  AvgEffectiveBid
    #  AvgImpressionPosition  AvgTrafficVolume  AvgClickPosition
    #  visits  users  goals  conversion_rate

    columns = ["Impressions", "Clicks", "Cost", "AvgCpc", "goals", "conversion_rate",
               "AvgImpressionPosition", 'AvgTrafficVolume', 'AvgClickPosition', ]
    titles_graphs = ["Показы",
                     "Клики",
                     "Расход (₽)",
                     "Ср. CPC (₽)",
                     "Достижение изб. целей (шт.)",
                     "Конверсия по изб. целям (%)",
                     "Ср. поз. показа поиск",
                     "Средний объем трафика поиска",
                     "Средняя позиция клика поиска",]
    # Вызываем функцию проверки
    # validate_data(dataframes, columns)
    plot_metrics(dataframes, line_labels, line_colors, client_params['id'], columns, titles_graphs)










