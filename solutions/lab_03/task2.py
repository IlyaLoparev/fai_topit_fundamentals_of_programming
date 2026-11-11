measurements = [12, 15, 11, 18, 18, 9, 21, 15, 7, 18]
print("measurements =", measurements)

# ---------- Один проход: сумма, min, max, чётные ----------
total = 0
mn = measurements[0]
mx = measurements[0]
even_count = 0

for v in measurements:
    total += v
    if v < mn:
        mn = v
    if v > mx:
        mx = v
    if v % 2 == 0:
        even_count += 1

print(f"Сумма:    {total}")
print(f"Минимум:  {mn}")
print(f"Максимум: {mx}")
print(f"Чётных:   {even_count}")

# ---------- Второй проход: выше среднего ----------
average = total / len(measurements)
print(f"Среднее:  {average:.3f}")

above = 0
for v in measurements:
    if v > average:
        above += 1
print(f"Выше среднего: {above}")

# ---------- Линейный поиск ----------
print("\n=== Линейный поиск ===")
raw = input("Введите число (Enter = 18): ").strip()
target = int(raw) if raw else 18

index = -1
for i in range(len(measurements)):
    if measurements[i] == target:
        index = i
        break

if index == -1:
    print(f"Число {target} не найдено, результат: -1")
else:
    print(f"Первое вхождение {target}: индекс {index}")

# ---------- Проверка простоты ----------
print("\n=== Простота числа ===")
n = 97
if n < 2:
    is_prime = False
else:
    is_prime = True
    d = 2
    while d * d <= n:
        if n % d == 0:
            is_prime = False
            break
        d += 1
print(f"{n}: {'простое' if is_prime else 'не простое'}")

# ---------- Сортировка выбором ----------
print("\n=== Сортировка выбором ===")

arr = list(measurements)
n_len = len(arr)
for i in range(n_len - 1):
    min_idx = i
    for j in range(i + 1, n_len):
        if arr[j] < arr[min_idx]:
            min_idx = j
    if min_idx != i:
        arr[i], arr[min_idx] = arr[min_idx], arr[i]

print("Исходный:", measurements)
print("Отсортированный:", arr)

# ---------- Линейный и бинарный поиск со счётчиком ----------
def linear_search_count(array, target):
    comparisons = 0
    for i in range(len(array)):
        comparisons += 1
        if array[i] == target:
            return i, comparisons
    return -1, comparisons

def binary_search_count(array, target):
    lo = 0
    hi = len(array) - 1
    comparisons = 0
    while lo <= hi:
        mid = (lo + hi) // 2
        comparisons += 1
        if array[mid] == target:
            return mid, comparisons
        elif array[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1, comparisons

# ---------- Эксперимент ----------
print("\n=== Сравнение числа сравнений ===")
print(f"{'n':>6} | {'linear':>6} | {'binary':>6}")
print("-" * 34)

# возьмём отсортированный массив из 10, 100, 1000 элементов
for n in (10, 100, 1000):
    big = list(range(0, n * 3, 3))
    # ищем элемент, которого точно нет — худший случай
    miss = n * 3 + 1
    _, lin = linear_search_count(big, miss)
    _, bin_ = binary_search_count(big, miss)
    print(f"{n:>6} | {lin:>10} | {bin_:>10}")