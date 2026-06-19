import sqlite3
from db import get_db_path

db_path = get_db_path.get_db_path()


# Функция для создания таблицы и добавления данных по балансам
def save_balance_to_db(data, db=db_path):
    # Подключение к базе данных
    conn = sqlite3.connect(db)
    cursor = conn.cursor()

    # Создание таблицы (один раз, если её нет)
    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS {'balances'} (
        _id TEXT PRIMARY KEY,
        date TEXT,
        timestamp INTEGER,
        client_id TEXT,
        client_name TEXT,
        balance REAL,
        balance_vat REAL
    )
    """
    cursor.execute(create_table_query)

    # Добавление данных в таблицу
    placeholders = ", ".join(["?" for _ in data])
    insert_query = f"INSERT OR REPLACE INTO {'balances'} ({', '.join(data.keys())}) VALUES ({placeholders})"
    cursor.execute(insert_query, tuple(data.values()))

    # Сохранение изменений и закрытие соединения
    conn.commit()
    conn.close()
