# Задание 5. Анализатор учебных результатов

students = {
    "Анна":  [78, 91, 84, 88],
    "Борис": [60, 72, 68],
    "Дарья": [95, 93, 97, 90],
    "Илья":  [55, 61],
}

# ---------- Обязательные функции ----------

def mean(values):
    if not values:
        return 0.0
    total = 0.0
    for v in values:
        total += v
    return total / len(values)


def minimum(values):
    if not values:
        return 0
    m = values[0]
    for v in values[1:]:
        if v < m:
            m = v
    return m


def maximum(values):
    if not values:
        return 0
    m = values[0]
    for v in values[1:]:
        if v > m:
            m = v
    return m


def classify(score):
    if score >= 90:
        return "отличный"
    elif score >= 75:
        return "хороший"
    elif score >= 60:
        return "удовлетворительный"
    return "недостаточный"


def student_summary(name, results):
    m = mean(results)
    return {
        "name": name,
        "mean": m,
        "min": minimum(results),
        "max": maximum(results),
        "count": len(results),
        "category": classify(m),
    }


def find_top_students(students_data):
    if not students_data:
        return []
    best = None
    for name, results in students_data.items():
        m = mean(results)
        if best is None or m > best:
            best = m
    top = []
    for name, results in students_data.items():
        if mean(results) == best:
            top.append(name)
    return top


def group_summary(students_data):
    # статистика по студентам
    summaries = []
    for name, results in students_data.items():
        summaries.append(student_summary(name, results))

    # общий средний — по всем оценкам подряд
    all_scores = []
    for results in students_data.values():
        for v in results:
            all_scores.append(v)
    group_mean = mean(all_scores)

    # сколько студентов в каждой категории
    cat_counts = {
        "отличный": 0,
        "хороший": 0,
        "удовлетворительный": 0,
        "недостаточный": 0,
    }
    for s in summaries:
        cat_counts[s["category"]] += 1

    return {
        "students": summaries,
        "group_mean": group_mean,
        "category_counts": cat_counts,
        "leaders": find_top_students(students_data),
        "total_students": len(summaries),
    }


def format_report(student_data, group_data):
    lines = []
    lines.append("=" * 50)
    lines.append("ОТЧЁТ О РЕЗУЛЬТАТАХ ГРУППЫ")
    lines.append("=" * 50)
    lines.append(f"Всего студентов: {group_data['total_students']}")
    lines.append(f"Средний результат группы: {group_data['group_mean']:.2f}")
    lines.append("")

    # сводка по именам — для быстрого доступа
    summary_by_name = {}
    for s in group_data["students"]:
        summary_by_name[s["name"]] = s

    lines.append("Детали по студентам:")
    for name, results in student_data.items():
        s = summary_by_name[name]
        lines.append(f"  {name}: {results}")
        lines.append(
            f"    среднее={s['mean']:.2f}, "
            f"мин={s['min']}, макс={s['max']}, "
            f"категория={s['category']}"
        )

    lines.append("")
    if len(group_data["leaders"]) == 0:
        lines.append("Лидеры отсутствуют.")
    else:
        lines.append("Лидер(ы): " + ", ".join(group_data["leaders"]))

    lines.append("")
    lines.append("Распределение категорий:")
    for cat, cnt in group_data["category_counts"].items():
        lines.append(f"  {cat}: {cnt}")

    return "\n".join(lines)


# ---------- Шесть сценариев ----------
print("### Обычный набор ###")
print(format_report(students, group_summary(students)))

print("\n### Один студент ###")
data = {"Анна": [85, 90]}
print(format_report(data, group_summary(data)))

print("\n### Несколько лидеров ###")
data = {"A": [90, 90], "B": [90, 90], "C": [80]}
print(format_report(data, group_summary(data)))

print("\n### Пустая группа ###")
data = {}
print(format_report(data, group_summary(data)))

print("\n### Студент без результатов ###")
data = {"А": [90], "Б": [], "В": [70]}
print(format_report(data, group_summary(data)))

print("\n### Границы категорий ###")
data = {"X": [89, 90], "Y": [90, 90]}
print(format_report(data, group_summary(data)))

# исходные данные не изменились
assert students == {
    "Анна":  [78, 91, 84, 88],
    "Борис": [60, 72, 68],
    "Дарья": [95, 93, 97, 90],
    "Илья":  [55, 61],
}
print("\nИсходный словарь не изменился.")