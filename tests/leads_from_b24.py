import requests
from datetime import datetime, timedelta

# https://dev.1c-bitrix.ru/rest_help/crm/leads/crm_lead_list.php

# URL вашего вебхука, полученного в Битрикс24
webhook_url = 'https://akademiad.bitrix24.ru/rest/5729/s38r1mw3hefvtobl/'


# Функция для получения лидов за вчерашний день с фильтрацией по источнику и UTM-меткам
def get_yesterday_leads(source_id=None, utm_source=None, utm_medium=None, utm_campaign=None):
    method_url = webhook_url + 'crm.lead.list'

    # Определяем вчерашний день
    yesterday = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
    today = datetime.now().strftime('%Y-%m-%d')

    # Фильтр для получения лидов, созданных вчера
    params = {
        'filter': {
            '>=DATE_CREATE': yesterday,  # Дата начала
            '<DATE_CREATE': today  # Дата окончания (исключая текущий день)
        },
        'select': ['ID', 'TITLE', 'STATUS_ID', 'NAME', 'DATE_CREATE', 'SOURCE_ID', 'PHONE', 'EMAIL', 'UTM_SOURCE',
                   'UTM_MEDIUM', 'UTM_CAMPAIGN'],  # Поля, которые нужно получить
        'order': {'DATE_CREATE': 'ASC'}  # Сортировка по дате создания
    }

    # Добавляем фильтрацию по источнику лида (если указано)
    if source_id:
        params['filter']['SOURCE_ID'] = source_id

    # Добавляем фильтрацию по UTM-меткам (если указаны)
    if utm_source:
        params['filter']['UTM_SOURCE'] = utm_source
    if utm_medium:
        params['filter']['UTM_MEDIUM'] = utm_medium
    if utm_campaign:
        params['filter']['UTM_CAMPAIGN'] = utm_campaign

    headers = {'Content-Type': 'application/json'}

    # Делаем POST запрос с параметрами в теле
    response = requests.post(method_url, json=params, headers=headers)
    return response.json()


# Пример использования: фильтруем по источнику и UTM-меткам
source_id = 'WEB'  # Замените на нужный SOURCE_ID
# utm_source = 'yandex'  # Замените на нужный utm_source
utm_medium = 'cpc'  # Замените на нужный utm_medium
# utm_campaign = 'autumn_sale'  # Замените на нужный utm_campaign

# Получаем данные о лидах за вчерашний день
leads = get_yesterday_leads(utm_medium=utm_medium)

# Обрабатываем и выводим информацию о лидах
if 'result' in leads:
    print(f"Total Leads: {len(leads['result'])} \n") # количество лидов в ответе
    for lead in leads['result']:
        phones = ', '.join([phone['VALUE'] for phone in lead.get('PHONE', [])]) if 'PHONE' in lead else 'Not available'
        emails = ', '.join([email['VALUE'] for email in lead.get('EMAIL', [])]) if 'EMAIL' in lead else 'Not available'
        source = lead.get('SOURCE_ID', 'Not available')
        status = lead.get('STATUS_ID', 'Not available')
        utm_source = lead.get('UTM_SOURCE', 'Not available')
        utm_medium = lead.get('UTM_MEDIUM', 'Not available')
        utm_campaign = lead.get('UTM_CAMPAIGN', 'Not available')
        print(
            f"ID: {lead['ID']}, "
            f"Name: {lead['NAME']}, "
            f"Date: {lead['DATE_CREATE']}, "
            f"Source: {source}, "
            f"Status: {status}, "
            f"Phone: {phones}, "
            f"Email: {emails}, "
            f"UTM Source: {utm_source}, "
            f"UTM Medium: {utm_medium}, "
            f"UTM Campaign: {utm_campaign} \n"
        )
else:
    print("No leads found for yesterday.")
