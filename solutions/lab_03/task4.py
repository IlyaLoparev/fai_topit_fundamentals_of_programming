# ---------- Обязательные функции ----------
def arithmetic_mean(values: list[float]) -> float:
    """Возвращает среднее арифметическое непустого списка."""
    if not values:
        return 0.0
    total = 0.0
    for v in values:
        total += v
    return total / len(values)


def normalize_name(name: str) -> str:
    """Удаляет лишние пробелы и приводит каждую часть к нужному регистру."""
    parts = name.split()
    if not parts:
        return ""
    result = []
    for p in parts:
        result.append(p.capitalize())
    return " ".join(result)


def build_report(
    student: str,
    results: list[int],
    *,
    precision: int = 2,
    prefix: str = "Результат",
) -> str:
    """Формирует строковый отчёт о результатах студента."""
    if not results:
        return f"{prefix}: у студента {student} нет результатов."

    total = 0
    mn = results[0]
    mx = results[0]
    for v in results:
        total += v
        if v < mn:
            mn = v
        if v > mx:
            mx = v
    avg = total / len(results)

    return (f"{prefix} для {student}: "
            f"среднее={avg:.{precision}f}, мин={mn}, макс={mx}")


def collect_tags(*tags: str, lowercase: bool = True) -> tuple[str, ...]:
    """Возвращает очищенные теги без пустых и без повторов."""
    result = []
    for tag in tags:
        t = tag.strip()
        if lowercase:
            t = t.lower()
        if t == "":
            continue
        if t in result:
            continue
        result.append(t)
    return tuple(result)


# ---------- Проверки через assert ----------
print("=== Проверки ===")

assert arithmetic_mean([2.0, 4.0]) == 3.0
assert arithmetic_mean([]) == 0.0
assert arithmetic_mean([1.0, 2.0, 3.0]) == 2.0

assert normalize_name("  anna  maria  ") == "Anna Maria"
assert normalize_name("") == ""
assert normalize_name("ИВАН") == "Иван"

assert "нет результатов" in build_report("X", [])
assert "85.00" in build_report("A", [80, 90])
assert build_report("A", [], prefix="Итог").startswith("Итог")

assert collect_tags("A", "a", "B") == ("a", "b")
assert collect_tags(" x ", "", "x") == ("x",)
assert collect_tags("X", lowercase=False) == ("X",)

print("Все assert-проверки прошли.")

# ---------- Корректные вызовы ----------
print("\n=== Вызовы функций ===")

# позиционные
print(build_report("Анна", [78, 91, 84, 88]))

# только именованные (precision и prefix — keyword-only)
print(build_report("Анна", [78, 91, 84, 88], precision=1, prefix="Сводка"))

# распаковка списка через *
scores = [90, 85, 88]
print(build_report("Тест", scores))

# распаковка словаря через **
kwargs = {"precision": 3, "prefix": "Итог"}
print(build_report("Иван", scores, **kwargs))

# ---------- LEGB ----------
print("\n=== LEGB ===")

course = "Python"     # глобальная переменная

def outer():
    counter = 0       # переменная объемлющей области
    def inner():
        nonlocal counter
        counter += 1
        # course ищется в G, counter — в E (через nonlocal)
        return f"{course} #{counter}"
    return inner

show = outer()
print(show())    # Python #1
print(show())    # Python #2
print(show())    # Python #3
print("course остался:", course)
assert course == "Python"

# ---------- Ошибка изменяемого значения по умолчанию ----------
print("\n=== Изменяемое значение по умолчанию ===")

def add_result_broken(value, results=[]):
    results.append(value)
    return results

print("Плохо:")
print(add_result_broken(1))   # [1]
print(add_result_broken(2))   # [1, 2]  ← неожиданно!
print(add_result_broken(3))   # [1, 2, 3]

def add_result_fixed(value, results=None):
    if results is None:
        results = []
    results.append(value)
    return results

print("Хорошо:")
print(add_result_fixed(1))    # [1]
print(add_result_fixed(2))    # [2]
print(add_result_fixed(3))    # [3]

# ---------- Функции высшего порядка ----------
print("\n=== Функция как аргумент ===")

def apply_to_results(operation, values):
    result = []
    for v in values:
        result.append(operation(v))
    return result

def double(x):
    return x * 2

values = [50, 70, 85, 90]
print("double:     ", apply_to_results(double, values))
print("lambda +10: ", apply_to_results(lambda x: x + 10, values))

# ---------- Замыкание ----------
print("\n=== Фабрика проверок ===")

def make_threshold_checker(threshold):
    def checker(value):
        return value >= threshold
    return checker

check_75 = make_threshold_checker(75)
check_90 = make_threshold_checker(90)

print(">=75:", [check_75(v) for v in values])
print(">=90:", [check_90(v) for v in values])
assert check_75(75) is True
assert check_90(75) is False