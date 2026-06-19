import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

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

# Функция для рисования графиков
def plot_metrics(dfs, labels, colors, columns_to_plot=None, titles=None):
    """
    Построение графиков по указанным колонкам.

    :param dfs: Список DataFrame для анализа.
    :param labels: Названия линий.
    :param colors: Цвета линий.
    :param columns_to_plot: Список колонок для построения графиков.
                            Если None, используются все колонки, кроме 'Date'.
    """

    # Устанавливаем тему
    sns.set_theme(style="whitegrid")

    if not columns_to_plot:
        # Если список не указан, используем все колонки, кроме 'Date'
        columns_to_plot = list(set(dfs[0].columns) - {"Date"})

    num_columns = len(columns_to_plot)
    rows = (num_columns + 2) // 3  # Определяем количество строк для сетки
    fig, axes = plt.subplots(rows, 3, figsize=(20, 5 * rows), sharex=True)
    axes = axes.flatten()  # Разглаживаем массив осей

    # Если пользовательские заголовки не указаны или недостаточно, используем названия колонок
    if titles is None or len(titles) < num_columns:
        titles = columns_to_plot

    for i, column in enumerate(columns_to_plot):
        if i >= len(axes):
            break
        ax = axes[i]
        for idx, (df, label, color) in enumerate(zip(dfs, labels, colors)):
            sns.lineplot(
                ax=ax,
                x=pd.to_datetime(df["Date"]),
                y=df[column],
                label=label,
                marker="o",
                color=color,
            )
            # Отображаем значения только для ключевых точек (каждые 5 дней)
            for j, (x, y) in enumerate(zip(pd.to_datetime(df["Date"]), df[column])):
                if j % 5 == 0:  # Показываем значение только для каждого 5-го дня
                    jitter_days = int(np.random.uniform(-0.1, 0.1) * 24)  # Jitter в часах
                    ax.text(
                        x + pd.Timedelta(hours=jitter_days),
                        y,
                        f"{y:.0f}",
                        fontsize=7,
                        ha='center',
                        va='bottom',
                        color=color,
                    )
        # Используем пользовательский заголовок или название колонки
        ax.set_title(titles[i], fontsize=12)
        ax.set_xlabel("Дата", fontsize=10)
        ax.set_ylabel("Значение", fontsize=10)
        ax.legend(fontsize=8)
        ax.grid(True)

        # Наклон подписей дат на оси X
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right', fontsize=8)

    # Скрываем пустые подграфики
    for j in range(len(columns_to_plot), len(axes)):
        axes[j].axis("off")

    plt.tight_layout()
    plt.savefig("lineplots_updated.png")
    plt.show()


# Список DataFrame для анализа
dfs = [df1, df2, df3]

# Настройка названий и цветов для каждой линии
line_labels = ["Общий", "Поиск", "Сети"]
line_colors = ["#6495ED", "#87C99C", "#FFA07A"]  # Синий, зеленый, оранжевый

# Расширенная палитра (на случай замены)
full_palette = {
    "black": "#000000",
    "red": "#E74C3C",
    "yellow": "#F7DC6F",
}

columns_to_plot = ["Impressions", "Clicks", "Cost"]
titles = ["Общее число показов", "Число кликов", "Затраты на рекламу"]
plot_metrics(dfs, line_labels, line_colors, columns_to_plot, titles)