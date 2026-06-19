import sqlite3

def create_database():
    # Создаем подключение к базе данных (если файла не существует, он будет создан)
    conn = sqlite3.connect("../db/axdtl_ad.db")
    cursor = conn.cursor()

    # Создаем таблицу clients
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id TEXT PRIMARY KEY,
            name TEXT,
            yd_login TEXT,
            ym_id TEXT,
            is_elama INTEGER,
            yd_buget REAL
        )
    ''')

    # Сохраняем изменения и закрываем соединение
    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_database()
    print("База данных и таблица clients успешно созданы.")