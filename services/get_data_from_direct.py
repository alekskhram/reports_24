import pandas as pd

# Pandas options
pd.set_option('display.max_columns', None)  # Выводить все колонки
pd.set_option('display.width', None)  # Выводить без переноса



def from_direct_to_df(y_client, body):
    """
    :param y_client: объект класса YandexAdAPI
    :param body: тело запроса к API
    :return: DataFrame с данными Яндекс Директ
    """

    # Получаем данные
    df_from_direct = y_client.get_data_from_v5_reports(body)
    # Заменяем все значения "--" на 0
    df_from_direct.replace('--', 0, inplace=True)

    return df_from_direct



