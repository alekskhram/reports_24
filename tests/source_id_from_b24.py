def get_lead_fields():
    method_url = webhook_url + 'crm.lead.fields'
    response = requests.get(method_url)
    return response.json()

# Получаем возможные поля для лидов, включая значения SOURCE_ID
fields = get_lead_fields()
print(fields)
