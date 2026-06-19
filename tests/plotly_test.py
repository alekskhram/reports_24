import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Создаем три примера DataFrame с тестовыми данными
data1 = {
    "Date": pd.date_range("2023-01-01", periods=30, freq="D").strftime("%Y-%m-%d"),
    "Impressions": [i * 100 for i in range(30)],
    "WeightedImpressions": [i * 120 for i in range(30)],
    "Clicks": [i * 10 for i in range(30)],
    "Ctr": [i / 10 for i in range(30)],
    "Cost": [i * 50 for i in range(30)],
    "AvgCpc": [i * 5 for i in range(30)],
}
data2 = {
    "Date": pd.date_range("2023-01-01", periods=30, freq="D").strftime("%Y-%m-%d"),
    "Impressions": [i * 150 for i in range(30)],
    "WeightedImpressions": [i * 130 for i in range(30)],
    "Clicks": [i * 12 for i in range(30)],
    "Ctr": [i / 12 for i in range(30)],
    "Cost": [i * 55 for i in range(30)],
    "AvgCpc": [i * 6 for i in range(30)],
}
data3 = {
    "Date": pd.date_range("2023-01-01", periods=30, freq="D").strftime("%Y-%m-%d"),
    "Impressions": [i * 200 for i in range(30)],
    "WeightedImpressions": [i * 140 for i in range(30)],
    "Clicks": [i * 15 for i in range(30)],
    "Ctr": [i / 15 for i in range(30)],
    "Cost": [i * 60 for i in range(30)],
    "AvgCpc": [i * 7 for i in range(30)],
}

# Преобразуем в DataFrame
df1 = pd.DataFrame(data1)
df2 = pd.DataFrame(data2)
df3 = pd.DataFrame(data3)

# Список DataFrame для анализа
dfs = [df1, df2, df3]

# Настройка названий и цветов для каждой линии
line_labels = ["Dataset 1", "Dataset 2", "Dataset 3"]
line_colors = ["#6495ED", "#87C99C", "#FFA07A"]  # Синий, зеленый, оранжевый

# Функция для создания интерактивных графиков
def plot_interactive_metrics(dfs, labels, colors, columns_to_plot=None, titles=None):
    """
    Построение интерактивных графиков с помощью Plotly.

    :param dfs: Список DataFrame для анализа.
    :param labels: Названия линий.
    :param colors: Цвета линий.
    :param columns_to_plot: Список колонок для построения графиков.
                            Если None, используются все колонки, кроме 'Date'.
    :param titles: Список пользовательских заголовков для графиков.
                   Если None или короче, чем количество графиков, используется имя колонки.
    """
    if not columns_to_plot:
        # Если список не указан, используем все колонки, кроме 'Date'
        columns_to_plot = list(set(dfs[0].columns) - {"Date"})

    num_columns = len(columns_to_plot)

    # Создаем сетку графиков
    fig = make_subplots(
        rows=(num_columns + 2) // 3,
        cols=3,
        subplot_titles=titles or columns_to_plot,
        vertical_spacing=0.2,  # Увеличиваем пространство между графиками
        horizontal_spacing=0.1,
    )

    # Добавляем трейсы для каждой колонки
    for i, column in enumerate(columns_to_plot):
        row = (i // 3) + 1  # Определяем строку
        col = (i % 3) + 1   # Определяем столбец
        for idx, (df, label, color) in enumerate(zip(dfs, labels, colors)):
            fig.add_trace(
                go.Scatter(
                    x=pd.to_datetime(df["Date"]),
                    y=df[column],
                    mode="lines+markers",
                    name=f"{label} ({column})",
                    line=dict(color=color),
                    hovertemplate=f"Date: %{{x}}<br>{column}: %{{y:.0f}}<extra></extra>",
                ),
                row=row,
                col=col,
            )

    # Обновляем layout
    fig.update_layout(
        height=600 * ((num_columns + 2) // 3),  # Увеличиваем высоту
        width=1800,  # Увеличиваем ширину
        title_text="Интерактивные графики",
        showlegend=True,
        legend=dict(font=dict(size=12)),  # Увеличиваем размер шрифта легенды
        margin=dict(l=50, r=50, t=100, b=50),  # Отступы
    )

    # Настройка осей
    fig.update_xaxes(
        title_text="Date",
        tickangle=45,
        tickfont=dict(size=12),  # Увеличиваем размер шрифта для подписей осей
        title_font=dict(size=14),  # Увеличиваем размер шрифта для названия оси X
    )
    fig.update_yaxes(
        title_text="Value",
        tickfont=dict(size=12),  # Увеличиваем размер шрифта для подписей осей
        title_font=dict(size=14),  # Увеличиваем размер шрифта для названия оси Y
    )

    # Показываем график
    fig.show()
    fig.write_html("interactive_plots.html")


# Вызов функции с указанием конкретных колонок и заголовков
columns_to_plot = ["Impressions", "Clicks", "Cost"]
titles = ["Общее число показов", "Число кликов", "Затраты на рекламу"]
plot_interactive_metrics(dfs, line_labels, line_colors, columns_to_plot, titles)