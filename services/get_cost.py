import os
from dotenv import load_dotenv
from api.yandex_api import YandexAdAPI

load_dotenv()  # take environment variables

def get_cost_by_7_days(cl_id, client_token):
    """
    Get the cost of the current game.
    """
    # Создание экземпляра класса - клиента
    y_client = YandexAdAPI(cl_id, client_token)
    body_get_cost = {
        "params": {
            "SelectionCriteria": {
            },
            "FieldNames": [
                'Date',
                'AdNetworkType',
                'Clicks',
                'Cost',
            ],
            "ReportName": 'REPORT_COST',
            "ReportType": "CUSTOM_REPORT",
            "DateRangeType": 'LAST_7_DAYS',
            "Format": "TSV",
            "IncludeVAT": "YES",
            "IncludeDiscount": "NO"
        }
    }
    # Дней с показами = длина индекса DF, возвращаемого функцией
    data_cost = y_client.get_data_from_v5_reports(body_get_cost)
    return data_cost


if __name__ == '__main__':
    client = {'id': 'e-17486046',
              'name': 'Столетие СК',
              'yd_login': 'e-17486046',
              'ym_id': '37676445',
              'is_elama': True,
              'yd_budget': 100000.0,
              'token_yandex': 'TOKEN_ELAMA',
              'is_active': True,
              'min_reminder': 15000.0}
    TOKEN = os.getenv(client['token_yandex'])
    print (TOKEN)
    res = get_cost_by_7_days(client['yd_login'], TOKEN)
    print(res)
    sum_cost = round(res['Cost'].sum(), 2)
    mean_coast = round(res[res['Cost'] > 0]['Cost'].mean(), 2)
    days_cost = len(res[res['Cost'] > 0]['Cost'])
    print(sum_cost)
    print(mean_coast)
    print(days_cost)