# Задание 1. Условия и классификация данных

# ---------- Часть 1 + 2 + 3. Одна запись ----------
print("=== Одна запись ===")
score = int(input("Результат (0..100): "))
work_type = input("Тип работы (exam/project/practice): ").strip()
absences = int(input("Пропуски (0..5): "))

if not (0 <= score <= 100) or not (0 <= absences <= 5):
    print("Ошибка: значения вне допустимых диапазонов.")
else:
    # уровень
    if score >= 90:
        level = "отличный"
    elif score >= 75:
        level = "хороший"
    elif score >= 60:
        level = "удовлетворительный"
    else:
        level = "недостаточный"

    # понижение при пропусках > 3
    if absences > 3:
        if level == "отличный":
            level = "хороший"
        elif level == "хороший":
            level = "удовлетворительный"
        elif level == "удовлетворительный":
            level = "недостаточный"
        # "недостаточный" ниже не опускаем

    # пояснение через match/case
    match work_type:
        case "exam":
            what = "экзаменационная работа"
        case "project":
            what = "проектная работа"
        case "practice":
            what = "практическая работа"
        case _:
            what = "неизвестный тип работы"

    print(f"Результат={score}, {what}, пропуски={absences} -> {level} уровень")

# ---------- Часть 4. Тесты ----------
print("\n=== Тесты ===")

# (score, work_type, absences)
cases = [
    (0,   "exam",     0),
    (59,  "exam",     0),
    (60,  "project",  0),
    (74,  "practice", 0),
    (75,  "exam",     0),
    (89,  "exam",     0),
    (90,  "exam",     0),
    (100, "exam",     0),
    (100, "exam",     4),    # понижение: отличный -> хороший
    (0,   "exam",     5),    # ниже "недостаточный" не уходит
    (85,  "unknown",  0),    # неизвестный тип
]

for score, work_type, absences in cases:
    if not (0 <= score <= 100) or not (0 <= absences <= 5):
        print(f"({score}, {work_type!r}, {absences}) -> ошибка входных данных")
        continue

    if score >= 90:
        level = "отличный"
    elif score >= 75:
        level = "хороший"
    elif score >= 60:
        level = "удовлетворительный"
    else:
        level = "недостаточный"

    if absences > 3:
        order = ["недостаточный", "удовлетворительный", "хороший", "отличный"]
        idx = order.index(level)
        if idx > 0:
            level = order[idx - 1]

    match work_type:
        case "exam":
            what = "экзаменационная работа"
        case "project":
            what = "проектная работа"
        case "practice":
            what = "практическая работа"
        case _:
            what = "неизвестный тип"

    print(f"({score}, {work_type!r}, {absences}) -> {level}; {what}")

# ---------- Практическое расширение ----------
print("\n=== Пакет из 10+ записей ===")

records = [
    (92,  "exam",     0),
    (81,  "project",  2),
    (67,  "practice", 4),
    (55,  "exam",     1),
    (100, "exam",     5),
    (75,  "project",  0),
    (89,  "practice", 3),
    (85,  "exam",     2),
    (10,  "unknown",  0),
    (78,  "project",  0),
    (95,  "practice", 4),
    (60,  "exam",     0),
]

counts = {
    "отличный": 0,
    "хороший": 0,
    "удовлетворительный": 0,
    "недостаточный": 0,
}

for score, work_type, absences in records:
    if not (0 <= score <= 100) or not (0 <= absences <= 5):
        print(f"({score}, {work_type!r}, {absences}) -> пропущено: некорректные данные")
        continue

    if score >= 90:
        level = "отличный"
    elif score >= 75:
        level = "хороший"
    elif score >= 60:
        level = "удовлетворительный"
    else:
        level = "недостаточный"

    if absences > 3:
        order = ["недостаточный", "удовлетворительный", "хороший", "отличный"]
        idx = order.index(level)
        if idx > 0:
            level = order[idx - 1]

    match work_type:
        case "exam":
            what = "экзаменационная работа"
        case "project":
            what = "проектная работа"
        case "practice":
            what = "практическая работа"
        case _:
            what = "неизвестный тип"

    print(f"Результат={score:3d}, {what}, пропуски={absences} -> {level}")
    counts[level] += 1

print("\n=== Сводка ===")
for level, count in counts.items():
    print(f"{level}: {count}")

# Исходный список не изменился (мы его только читали в цикле)
print("\nИсходный список не изменялся:", len(records) == 12)
