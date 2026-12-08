"""Задание 1. Протокол итерации."""

from __future__ import annotations

from typing import Any, Iterable, Iterator


def consume(iterable: Iterable[Any]) -> list:
    """Собирает элементы iterable, вручную используя iter() и next().

    Не использует цикл for, list(iterable) и готовые функции накопления.
    Завершение итерации обрабатывается через StopIteration.
    """
    iterator = iter(iterable)
    result = []
    while True:
        try:
            item = next(iterator)
        except StopIteration:
            break
        result.append(item)
    return result


def my_enumerate(iterable: Iterable[Any], start: int = 0) -> Iterator[tuple[int, Any]]:
    """Упрощённый аналог enumerate(): выдаёт пары (индекс, элемент)."""
    index = start
    for item in iterable:
        yield index, item
        index += 1


def my_zip(first: Iterable[Any], second: Iterable[Any]) -> Iterator[tuple[Any, Any]]:
    """Упрощённый аналог zip() для двух источников.

    Завершается, когда исчерпан самый короткий из них.
    """
    it_first = iter(first)
    it_second = iter(second)
    while True:
        try:
            a = next(it_first)
            b = next(it_second)
        except StopIteration:
            return
        yield a, b


def numbers_gen(n: int) -> Iterator[int]:
    """Вспомогательный генератор 0..n-1 для проверок."""
    for i in range(n):
        yield i


if __name__ == "__main__":
    # ------------------------------------------------------------------
    # 1. Исследование протокола
    # ------------------------------------------------------------------
    print("=== 1. Исследование iter() / next() ===")
    values = [10, 20, 30]
    iterator = iter(values)

    print("iterator is values:", iterator is values)            # False
    print("iter(iterator) is iterator:", iter(iterator) is iterator)  # True
    print(next(iterator))
    print(next(iterator))
    print(next(iterator))

    # Четвёртый вызов: фиксируем исключение, затем строку закомментируем.
    try:
        next(iterator)
    except StopIteration:
        print("Четвёртый next() -> StopIteration")
    # print(next(iterator))   # <- вызывает StopIteration, поэтому закомментировано

    # ------------------------------------------------------------------
    # 2. consume()
    # ------------------------------------------------------------------
    print("\n=== 2. consume() ===")
    print("список :", consume([1, 2, 3]))
    print("кортеж :", consume((4, 5, 6)))
    print("строка :", consume("abc"))
    print("range  :", consume(range(5)))

    partly = iter([1, 2, 3, 4, 5])
    next(partly)
    next(partly)
    print("частично использованный итератор (2 элемента уже взяты):", consume(partly))
    print("он же повторно:", consume(partly))

    # ------------------------------------------------------------------
    # 3. Повторный обход списка и итератора
    # ------------------------------------------------------------------
    print("\n=== 3. Повторный обход ===")
    data = [1, 2, 3]
    print("список, 1-й обход:", consume(data))
    print("список, 2-й обход:", consume(data))
    it = iter(data)
    print("итератор, 1-й обход:", consume(it))
    print("итератор, 2-й обход:", consume(it))

    # ------------------------------------------------------------------
    # 4. my_enumerate / my_zip
    # ------------------------------------------------------------------
    print("\n=== 4. my_enumerate / my_zip ===")
    print("my_enumerate(['a','b','c'], 1):", list(my_enumerate(["a", "b", "c"], start=1)))
    print("my_enumerate('xyz')           :", list(my_enumerate("xyz")))
    print("my_enumerate(генератор)       :", list(my_enumerate(numbers_gen(3), start=10)))

    print("my_zip(список, строка):", list(my_zip([1, 2, 3], "ab")))
    print("my_zip(строка, генератор):", list(my_zip("hello", numbers_gen(3))))
    print("my_zip(пустой, список):", list(my_zip([], [1, 2])))

    # Проверка на StepRange из задания 2
    from task_2 import StepRange

    sr = StepRange(0, 10, 3)
    print("my_enumerate(StepRange(0,10,3)):", list(my_enumerate(sr)))
    print("my_zip(StepRange, список)      :", list(my_zip(sr, ["a", "b", "c", "d", "e"])))

    # Сверка со встроенными
    assert list(my_enumerate("xyz", 5)) == list(enumerate("xyz", 5))
    assert list(my_zip([1, 2, 3], "ab")) == list(zip([1, 2, 3], "ab"))
    print("Сверка со встроенными enumerate/zip прошла успешно")