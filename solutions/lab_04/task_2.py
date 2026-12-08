"""Задание 2. Собственный итератор.

Реализованы:
* StepRange         — итерируемый объект (iterable), хранит только start/stop/step;
* StepRangeIterator — итератор, хранит текущее состояние одного обхода.
"""

from __future__ import annotations

import sys
import time
from typing import Iterator


class StepRangeIterator:
    """Итератор по StepRange. Хранит состояние одного конкретного обхода."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        self._current = start
        self._stop = stop
        self._step = step

    def __iter__(self) -> StepRangeIterator:
        """Итератор возвращает сам себя (требование протокола итератора)."""
        return self

    def __next__(self) -> int:
        """Возвращает следующее значение или возбуждает StopIteration."""
        if self._step > 0:
            finished = self._current >= self._stop
        else:
            finished = self._current <= self._stop
        if finished:
            raise StopIteration
        value = self._current
        self._current += self._step
        return value

    def __repr__(self) -> str:
        return (
            f"StepRangeIterator(current={self._current}, "
            f"stop={self._stop}, step={self._step})"
        )


class StepRange:
    """Последовательность целых чисел с произвольным ненулевым шагом.

    Значения не хранятся: каждое вычисляется «на лету» по формуле
    start + k * step, пока не будет достигнут stop (не включая его).
    """

    def __init__(self, start: int, stop: int, step: int = 1) -> None:
        for name, value in (("start", start), ("stop", stop), ("step", step)):
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{name} должен быть целым числом, получено {value!r}")
        if step == 0:
            raise ValueError("Шаг step не может быть равен нулю")
        self._start = start
        self._stop = stop
        self._step = step

    @property
    def start(self) -> int:
        """Начало диапазона (включительно)."""
        return self._start

    @property
    def stop(self) -> int:
        """Конец диапазона (не включается)."""
        return self._stop

    @property
    def step(self) -> int:
        """Шаг диапазона (ненулевой)."""
        return self._step

    def __iter__(self) -> StepRangeIterator:
        """Каждый вызов создаёт НОВЫЙ независимый итератор."""
        return StepRangeIterator(self._start, self._stop, self._step)

    def __len__(self) -> int:
        """Число элементов — вычисляется формулой, без перебора."""
        if self._step > 0:
            span = self._stop - self._start
            step = self._step
        else:
            span = self._start - self._stop
            step = -self._step
        if span <= 0:
            return 0
        return (span + step - 1) // step

    def __contains__(self, item: object) -> bool:
        """Проверка принадлежности за O(1), без перебора значений."""
        if not isinstance(item, int) or isinstance(item, bool):
            return False
        if self._step > 0:
            in_bounds = self._start <= item < self._stop
        else:
            in_bounds = self._stop < item <= self._start
        return in_bounds and (item - self._start) % self._step == 0

    def __repr__(self) -> str:
        return f"StepRange({self._start}, {self._stop}, {self._step})"


def count_steps_linear(rng: StepRange, target: int) -> int:
    """Явный последовательный обход; возвращает число сделанных сравнений."""
    comparisons = 0
    for value in rng:
        comparisons += 1
        if value == target:
            break
    return comparisons


if __name__ == "__main__":
    # --- Базовый пример из условия ---
    numbers = StepRange(2, 11, 3)
    print("StepRange(2, 11, 3) ->", list(numbers))

    # --- Проверяемые случаи ---
    print("\n--- Проверка случаев ---")
    cases = [(0, 5, 1), (5, 0, -1), (0, 0, 1), (0, 5, -1)]
    for args in cases:
        r = StepRange(*args)
        print(f"{r!r:22} -> {list(r)}   len={len(r)}")

    # --- Нулевой шаг ---
    print("\n--- Нулевой шаг ---")
    try:
        StepRange(0, 10, 0)
    except ValueError as exc:
        print("ValueError:", exc)

    # --- Многократный обход ---
    print("\n--- Многократный обход ---")
    r = StepRange(0, 10, 4)
    print("Первый обход: ", list(r))
    print("Второй обход: ", list(r))

    # --- Два независимых итератора ---
    print("\n--- Два независимых итератора ---")
    r = StepRange(10, 40, 10)
    it_a = iter(r)
    it_b = iter(r)
    print("it_a is it_b:", it_a is it_b)
    print(f"{'шаг':<4}{'действие':<12}{'результат':<14}{'it_a':<48}it_b")
    print(f"{0:<4}{'(старт)':<12}{'':<14}{it_a!r:<48}{it_b!r}")
    plan = ["a", "b", "a", "b", "a", "b", "a"]
    for step_no, which in enumerate(plan, start=1):
        it = it_a if which == "a" else it_b
        try:
            result = str(next(it))
        except StopIteration:
            result = "StopIteration"
        print(f"{step_no:<4}{'next(it_' + which + ')':<12}{result:<14}{it_a!r:<48}{it_b!r}")

    # --- Расширение: len, in, repr ---
    print("\n--- len / in / repr ---")
    big = StepRange(0, 1_000_000, 3)
    print("repr:", repr(big), "| len:", len(big))
    print("999999 in big:", 999_999 in big)
    print("1000 in big:", 1000 in big)
    neg = StepRange(10, -5, -5)
    print(neg, "->", list(neg), "| 0 in neg:", 0 in neg, "| 3 in neg:", 3 in neg)

    # --- Сравнение числа операций ---
    print("\n--- Сравнение: __contains__ и последовательный обход ---")
    target = 999_999
    t0 = time.perf_counter()
    found = target in big
    t_contains = time.perf_counter() - t0
    t0 = time.perf_counter()
    comparisons = count_steps_linear(big, target)
    t_linear = time.perf_counter() - t0
    print(f"__contains__: найдено={found}, операций ~ 1 (константа), время {t_contains * 1e6:.2f} мкс")
    print(f"перебор:      операций (сравнений) = {comparisons}, время {t_linear * 1e3:.2f} мс")

    # --- Память ---
    print("\n--- Память ---")
    print("sys.getsizeof(StepRange(0, 1_000_000, 3)) =", sys.getsizeof(big), "байт (не зависит от длины)")
    as_list = list(big)
    print("sys.getsizeof(list(...)) =", sys.getsizeof(as_list), "байт (растёт с числом элементов)")