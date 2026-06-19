import pandas as pd
import plotly.graph_objects as go

# Создаем пример DataFrame
data = {
    "Date": pd.date_range("2023-01-01", periods=5, freq="D"),
    "Impressions": [100, 200, 150, 300, 250],
    "Clicks": [10, 20, 15, 30, 25],
    "Cost": [50.5, 60.0, 45.2, 70.8, 65.0],
}
df = pd.DataFrame(data)

# Функция для создания таблицы
def create_plotly_table(df, title="Таблица данных"):
    """
    Создает интерактивную таблицу из DataFrame с помощью Plotly.

    :param df: DataFrame для отображения.
    :param title: Заголовок таблицы.
    """
    # Определяем заголовки столбцов
    header_values = list(df.columns)
    # Определяем значения ячеек
    cell_values = [df[col] for col in df.columns]

    # Создаем объект таблицы
    fig = go.Figure(
        data=[
            go.Table(
                header=dict(
                    values=header_values,
                    fill_color="#222222",  # Цвет фона заголовков
                    line_color="white",  # Цвет линий
                    font=dict(color="white", size=14),  # Цвет и размер шрифта
                    align="left",  # Выравнивание текста
                ),
                cells=dict(
                    values=cell_values,
                    fill_color=[["#f9f9f9", "#ffffff"] * len(df)],  # Альтернирующий цвет строк
                    line_color="lightgrey",  # Цвет линий
                    font=dict(color="#222222", size=12),  # Цвет и размер шрифта
                    align="left",  # Выравнивание текста
                ),
            )
        ]
    )

    # Обновляем layout
    fig.update_layout(
        title_text=title,  # Заголовок таблицы
        title_font=dict(size=16, color="#333333"),  # Настройки шрифта заголовка
        width=800,  # Ширина таблицы
        height=400,  # Высота таблицы
        margin=dict(l=10, r=10, t=50, b=10),  # Отступы
    )

    # Показываем таблицу
    fig.show()
    fig.write_html("plotly_table.html")

# Вызываем функцию для создания таблицы
create_plotly_table(df, title="Пример таблицы данных")