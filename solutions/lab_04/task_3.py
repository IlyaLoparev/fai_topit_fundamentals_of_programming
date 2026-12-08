"""Задание 3. Генераторы и ленивый конвейер."""

from __future__ import annotations

import tracemalloc
from collections import deque
from typing import Iterable, Iterator


# ----------------------------------------------------------------------
# Основные генераторы
# ----------------------------------------------------------------------
def read_measurements(lines: Iterable[str]) -> Iterator[float]:
    """Преобразует непустые строки в вещественные числа."""
    for line in lines:
        text = line.strip()
        if not text:
            continue
        yield float(text)


def filter_range(values: Iterable[float], minimum: float, maximum: float) -> Iterator[float]:
    """Пропускает только значения из закрытого диапазона [minimum, maximum]."""
    if minimum > maximum:
        raise ValueError("minimum не может быть больше maximum")
    for value in values:
        if minimum <= value <= maximum:
            yield value


def moving_average(values: Iterable[float], window_size: int) -> Iterator[float]:
    """Выдаёт скользящее среднее для заданного размера окна.

    Окно хранится в deque(maxlen=window_size): в памяти всегда не более
    window_size последних элементов. Ошибка некорректного размера окна
    возникает при первом next() — это особенность генераторных функций
    (тело не выполняется до первого обращения).
    """
    if not isinstance(window_size, int) or isinstance(window_size, bool) or window_size <= 0:
        raise ValueError(f"Размер окна должен быть положительным целым, получено {window_size!r}")
    window: deque[float] = deque(maxlen=window_size)
    for value in values:
        window.append(value)
        if len(window) == window_size:
            yield sum(window) / window_size


def build_pipeline(lines: Iterable[str], minimum: float, maximum: float, window: int) -> Iterator[float]:
    """Собирает конвейер: строки -> числа -> фильтр диапазона -> скользящее среднее."""
    numbers = read_measurements(lines)
    in_range = filter_range(numbers, minimum, maximum)
    return moving_average(in_range, window)


# ----------------------------------------------------------------------
# Практическое расширение: take / drop / batch
# ----------------------------------------------------------------------
def take(n: int, iterable: Iterable) -> Iterator:
    """Выдаёт первые n элементов, не забирая из источника лишнего."""
    if n < 0:
        raise ValueError("n не может быть отрицательным")
    if n == 0:
        return
    for index, item in enumerate(iterable, start=1):
        yield item
        if index >= n:
            return


def drop(n: int, iterable: Iterable) -> Iterator:
    """Пропускает первые n элементов, остальные выдаёт."""
    if n < 0:
        raise ValueError("n не может быть отрицательным")
    iterator = iter(iterable)
    for _ in range(n):
        try:
            next(iterator)
        except StopIteration:
            return
    yield from iterator


def batch(iterable: Iterable, size: int) -> Iterator[tuple]:
    """Группирует элементы в кортежи длиной size (последний может быть короче)."""
    if not isinstance(size, int) or size <= 0:
        raise ValueError("size должен быть положительным целым")
    buffer: list = []
    for item in iterable:
        buffer.append(item)
        if len(buffer) == size:
            yield tuple(buffer)
            buffer = []
    if buffer:
        yield tuple(buffer)


# ----------------------------------------------------------------------
# Сравнение памяти: ленивый конвейер и конвейер на списках
# ----------------------------------------------------------------------
N_ITEMS = 100_000


def lines_source(n: int) -> Iterator[str]:
    """Источник строк-измерений (ленивый)."""
    for i in range(n):
        yield str(i % 50)


def lazy_run(n: int) -> float:
    """Ленивый конвейер: в каждый момент в памяти один элемент (и окно)."""
    total = 0.0
    for value in build_pipeline(lines_source(n), 0.0, 100.0, 5):
        total += value
    return total


def eager_run(n: int) -> float:
    """Тот же расчёт, но каждый этап создаёт новый список ~из n чисел."""
    numbers = [float(line) for line in lines_source(n) if line.strip()]
    in_range = [v for v in numbers if 0.0 <= v <= 100.0]
    averages = [sum(in_range[i:i + 5]) / 5 for i in range(len(in_range) - 4)]
    return sum(averages)


def measure_peak(func, n: int) -> tuple[float, int]:
    """Возвращает (результат, пиковая память в байтах) по tracemalloc."""
    tracemalloc.start()
    result = func(n)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, peak


if __name__ == "__main__":
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]

    # --- Конвейер ---
    print("=== Конвейер: строки -> числа -> диапазон [10; 20] -> среднее (окно 2) ===")
    print("Исходные строки:", raw_lines)
    print("Числа          :", list(read_measurements(raw_lines)))
    print("После фильтра  :", list(filter_range(read_measurements(raw_lines), 10.0, 20.0)))

    pipeline = build_pipeline(raw_lines, 10.0, 20.0, 2)
    print("Тип конвейера  :", type(pipeline).__name__)
    first = next(pipeline)
    second = next(pipeline)
    print("Первые два значения через next():", first, second)
    print("Оставшиеся значения в список    :", list(pipeline))
    print("Повторный list() по исчерпанному:", list(pipeline))
    try:
        next(pipeline)
    except StopIteration:
        print("next() по исчерпанному генератору -> StopIteration")

    new_pipeline = build_pipeline(raw_lines, 10.0, 20.0, 2)
    print("Новый конвейер, полный список   :", list(new_pipeline))
    print("raw_lines не изменился          :", raw_lines)

    # --- Некорректное окно ---
    print("\n=== Некорректный размер окна ===")
    for bad in (0, -3, 2.5):
        try:
            next(moving_average([1.0, 2.0, 3.0], bad))
        except ValueError as exc:
            print(f"window_size={bad!r}: ValueError: {exc}")

    # --- Включения ---
    print("\n=== Включения ===")
    squares_even = [x * x for x in range(1, 21) if x % 2 == 0]
    print("Квадраты чётных 1..20:", squares_even)
    lengths = {len(s) for s in raw_lines if s}
    print("Множество длин непустых строк:", lengths)
    square_map = {n: n * n for n in range(1, 11)}
    print("Словарь число: квадрат:", square_map)
    total = sum(x * x for x in range(1_000_000))
    print("Сумма квадратов 0..999999 (генераторное выражение):", total)

    # Память: список-включение и генераторное выражение
    tracemalloc.start()
    s1 = sum([x * x for x in range(1_000_000)])
    _, peak_list = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    tracemalloc.start()
    s2 = sum(x * x for x in range(1_000_000))
    _, peak_gen = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert s1 == s2
    print(f"Пик памяти: list comprehension = {peak_list / 1024:.1f} КиБ, "
          f"генераторное выражение = {peak_gen / 1024:.1f} КиБ")

    # --- take / drop / batch ---
    print("\n=== take / drop / batch ===")
    print("take(3, range(10)):", list(take(3, range(10))))
    print("drop(7, range(10)):", list(drop(7, range(10))))
    print("batch(range(7), 3):", list(batch(range(7), 3)))

    # Проверка, что take не забирает лишнего из источника
    source = iter(range(10))
    print("take(2, source):", list(take(2, source)), "| следующий элемент источника:", next(source))

    # Бесконечный источник: take/batch не пытаются превратить его в список
    def naturals() -> Iterator[int]:
        n = 0
        while True:
            yield n
            n += 1

    print("take(5, naturals()):", list(take(5, naturals())))

    # Связка с конвейером измерений
    many_lines = (f"{8 + (i * 7) % 12}.0" for i in range(25))
    processed = build_pipeline(many_lines, 10.0, 18.0, 3)
    packages = batch(take(7, drop(2, processed)), 3)
    print("Пакеты обработанных значений (drop 2, take 7, batch 3):")
    for number, package in enumerate(packages, start=1):
        print(f"  пакет {number}: {[round(v, 3) for v in package]}")

    # --- tracemalloc: ленивый и «списочный» конвейеры ---
    print(f"\n=== tracemalloc: {N_ITEMS} измерений ===")
    res_lazy, peak_lazy = measure_peak(lazy_run, N_ITEMS)
    res_eager, peak_eager = measure_peak(eager_run, N_ITEMS)
    print(f"Ленивый конвейер : результат {res_lazy:.2f}, пик памяти {peak_lazy / 1024:.1f} КиБ")
    print(f"Конвейер на списках: результат {res_eager:.2f}, пик памяти {peak_eager / 1024:.1f} КиБ")
    print(f"Разница в пике памяти: примерно в {peak_eager / max(peak_lazy, 1):.0f} раз")