from datetime import datetime


# Конвертация в Unix-таймштамп
date_unix = int(datetime.now().timestamp())
print(date_unix)
# Обратное преобразование в datetime
unix_to_dt = datetime.fromtimestamp(date_unix)
print(str(unix_to_dt))

date = str(unix_to_dt.date())
print(date)
