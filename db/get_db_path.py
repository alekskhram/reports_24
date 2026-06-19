import os

def get_db_path():
    # Определяем путь к текущему файлу
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # Переходим на уровень выше (корень проекта)
    project_dir = os.path.dirname(current_dir)

    # Формируем путь к файлу test.db в папке database
    db_path = os.path.join(project_dir, 'db', 'axdtl_ad.db')

    # Возвращаем путь к БД
    return db_path

if __name__ == '__main__':
    print(get_db_path())