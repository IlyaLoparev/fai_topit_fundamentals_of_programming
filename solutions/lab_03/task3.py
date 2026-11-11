# Задание 3. Коллекции

submissions = [
    ("anna",  "lab_01", 5),
    ("boris", "lab_01", 4),
    ("anna",  "lab_02", 5),
    ("daria", "lab_01", 3),
    ("boris", "lab_02", 5),
    ("anna",  "lab_01", 4),
]

# ---------- 1. Множество студентов ----------
students_set = set()
for name, lab, score in submissions:
    students_set.add(name)
print("Студенты:", students_set)

# ---------- 2. Множество работ ----------
labs_set = set()
for name, lab, score in submissions:
    labs_set.add(lab)
print("Работы:", labs_set)

# ---------- 3. Попытки по студенту ----------
attempts = {}
for name, lab, score in submissions:
    if name not in attempts:
        attempts[name] = []
    attempts[name].append((lab, score))
print("Попытки:", attempts)

# ---------- 4. Лучший результат ----------
best = {}
for name, lab, score in submissions:
    key = (name, lab)
    if key not in best or score > best[key]:
        best[key] = score
print("Лучшие:", best)

# ---------- 5. Число попыток ----------
counts = {}
for name, lab, score in submissions:
    key = (name, lab)
    counts[key] = counts.get(key, 0) + 1
print("Попыток по парам:", counts)

# ---------- Студенты, сдавшие обе работы ----------
who_all = set()
for name, lab, score in submissions:
    # собираем все работы студента
    done = set()
    for l, s in attempts[name]:
        done.add(l)
    if "lab_01" in done and "lab_02" in done:
        who_all.add(name)
print("Сдали обе работы:", who_all)

# ---------- Добавление новой записи ----------
print("\n=== Добавление записи ===")
new_name = "elena"
new_lab = "lab_03"
new_score = 4

# просто повторяем те же действия для одной записи
students_set.add(new_name)
labs_set.add(new_lab)

if new_name not in attempts:
    attempts[new_name] = []
attempts[new_name].append((new_lab, new_score))

key = (new_name, new_lab)
if key not in best or new_score > best[key]:
    best[key] = new_score
counts[key] = counts.get(key, 0) + 1

print("Студенты теперь:", students_set)
print("Работы теперь:  ", labs_set)

# ---------- Текстовые запросы ----------
print("\n=== Текстовые запросы ===")

queries = [
    "student anna",
    "student nobody",
    "best anna lab_01",
    "best anna lab_99",
    "attempts boris lab_02",
    "completed lab_01",
    "completed lab_99",
    "unknown_cmd abc",
]

for query in queries:
    parts = query.split()
    cmd = parts[0]

    if cmd == "student" and len(parts) == 2:
        name = parts[1]
        if name in attempts:
            print(f"> {query}\n  {attempts[name]}")
        else:
            print(f"> {query}\n  нет такого студента")

    elif cmd == "best" and len(parts) == 3:
        key = (parts[1], parts[2])
        if key in best:
            print(f"> {query}\n  лучший = {best[key]}")
        else:
            print(f"> {query}\n  нет данных")

    elif cmd == "attempts" and len(parts) == 3:
        key = (parts[1], parts[2])
        if key in counts:
            print(f"> {query}\n  попыток = {counts[key]}")
        else:
            print(f"> {query}\n  нет данных")

    elif cmd == "completed" and len(parts) == 2:
        lab = parts[1]
        if lab not in labs_set:
            print(f"> {query}\n  такой работы не было")
        else:
            names = []
            for name, lst in attempts.items():
                for l, s in lst:
                    if l == lab:
                        names.append(name)
                        break
            print(f"> {query}\n  {names}")

    else:
        print(f"> {query}\n  неизвестная команда")