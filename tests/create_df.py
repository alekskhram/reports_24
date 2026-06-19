import pandas as pd
from services.dates import today, yesterday


# Универсальные периоды, за которые получаем и анализируем данные
dynamic_period = 'LAST_30_DAYS'
ctrl_period = 'LAST_7_DAYS'

# Создание ДатаФрейма, заполняемого от вчера (end=yesterday) на глубину 90 дней (periods=90) с шагом день (freq='D')
# https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.date_range.html
# https://www.w3resource.com/pandas/date_range.php
interval_df_by_date = pd.date_range(end=yesterday, periods=30, freq='D')
# Теперь создается собственно фрейм
df_date_interval = pd.DataFrame(interval_df_by_date)
df_date_interval.columns = ['Date']
df_date_interval['Date'] = df_date_interval['Date'].astype('str')

print(df_date_interval)