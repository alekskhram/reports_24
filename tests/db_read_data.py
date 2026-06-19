import sqlite3
import os

def get_db_path():
    # Определяем путь к текущему файлу
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Переходим на уровень выше (корень проекта)
    project_dir = os.path.dirname(current_dir)
    # Формируем путь к файлу test.db в папке database
    db_path = os.path.join(project_dir, 'db', 'axdtl_ad.db')
    return db_path

def _read_clients():
    # Подключаемся к базе данных
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()

    # Читаем данные из таблицы clients
    cursor.execute("SELECT * FROM clients")
    rows = cursor.fetchall()

    # Закрываем соединение
    conn.close()

    # Преобразуем данные в список словарей
    return [
        {
            "id": row[0],
            "name": row[1],
            "yd_login": row[2],
            "ym_id": row[3],
            "is_elama": bool(row[4]),
            "yd_buget": row[5],
            "token_yandex": row[6],
            "is_active": bool(row[7]),
        }
        for row in rows
    ]

def read_client_by_id(client_id):
    # Подключаемся к базе данных
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()

    # Читаем данные конкретного клиента по id
    cursor.execute("SELECT * FROM clients WHERE id = ?", (client_id,))
    row = cursor.fetchone()

    # Закрываем соединение
    conn.close()

    # Преобразуем данные в словарь, если запись найдена
    if row:
        return {
            "id": row[0],
            "name": row[1],
            "yd_login": row[2],
            "ym_id": row[3],
            "is_elama": bool(row[4]),
            "yd_buget": row[5],
            "token_yandex": row[6],
            "is_active": bool(row[7]),

        }
    return None

### --- ###

"""# Пример чтения данных конкретного клиента
client_id = "e-17430906"
client_data = read_client_by_id(client_id)
if client_data:
    print(f"Данные клиента с id '{client_id}': {client_data}")
else:
    print(f"Клиент с id '{client_id}' не найден.")


# Пример чтения данных
clients = read_clients()
for client in clients:
    print(client)"""

### --- ###