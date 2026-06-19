import sqlite3
from db import get_db_path

db_path = get_db_path.get_db_path()


def read_clients():
    # Подключаемся к базе данных
    conn = sqlite3.connect(db_path)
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
            "yd_budget": float(row[5]),
            "token_yandex": row[6],
            "is_active": bool(row[7]),
            "min_reminder": float(row[8])
        }
        for row in rows
    ]

if __name__ == "__main__":
    print("Действующие клиенты...")
    for client in read_clients():
        if client['is_active']:
            print(f'ID: {client['id']}, Name: {client["name"]}')