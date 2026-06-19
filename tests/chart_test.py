import matplotlib.pyplot as plt
import seaborn as sns

# Настройка стиля Seaborn
sns.set_theme(style="whitegrid")

# Данные для диаграмм
data = [
    {'values': [30, 40, 30], 'labels': ['A1', 'B1', 'C1'], 'title': 'Диаграмма 1'},
    {'values': [20, 50, 30], 'labels': ['A2', 'B2', 'C2'], 'title': 'Диаграмма 2'},
    {'values': [10, 60, 30], 'labels': ['A3', 'B3', 'C3'], 'title': 'Диаграмма 3'},
    {'values': [40, 30, 30], 'labels': ['A4', 'B4', 'C4'], 'title': 'Диаграмма 4'},
    {'values': [25, 35, 40], 'labels': ['A5', 'B5', 'C5'], 'title': 'Диаграмма 5'}
]

# Функция для отображения и процента, и значения
def make_autopct(values):
    def my_autopct(pct):
        total = sum(values)
        val = int(round(pct * total / 100.0))
        return f'{pct:.1f}% ({val})'  # Формат: процент (значение)
    return my_autopct

# Создание холста с 2 строками и 3 столбцами
fig, axes = plt.subplots(2, 3, figsize=(15, 10))  # 2 строки, 3 столбца
axes = axes.flatten()  # Преобразуем axes в одномерный массив для удобства

# Построение каждой диаграммы
for i, (ax, d) in enumerate(zip(axes, data)):
    wedges, texts, autotexts = ax.pie(
        d['values'],
        labels=d['labels'],
        autopct=make_autopct(d['values']),
        startangle=140,
        colors=sns.color_palette("pastel"),
        shadow=False,  # Без теней
        textprops={'fontsize': 10}
    )
    ax.set_title(d['title'], fontsize=12)  # Заголовок для каждой диаграммы

# Удаление пустого места для 6-й диаграммы (если нужно)
fig.delaxes(axes[5])

# Общий заголовок для всего холста
fig.suptitle('Пять круговых диаграмм на одном холсте', fontsize=16, y=1.02)

# Настройка layout
plt.tight_layout()

# Сохранение в файл
plt.savefig('multiple_pie_charts.png', dpi=300, bbox_inches='tight')

# Показать график
plt.show()