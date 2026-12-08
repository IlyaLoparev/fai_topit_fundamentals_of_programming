"""Задание 5. Расширяемый журнал учебного курса."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections import Counter
from datetime import datetime, timedelta
from statistics import mean
from typing import Any, Callable, Iterable, Iterator, overload

from task_4 import Submission


# ----------------------------------------------------------------------
# Иерархия событий (наследование)
# ----------------------------------------------------------------------
class CourseEvent(ABC):
    """Абстрактное событие учебного курса."""

    def __init__(self, created_at: datetime | None = None) -> None:
        self._created_at = created_at or datetime.now()

    @property
    def created_at(self) -> datetime:
        """Время создания события."""
        return self._created_at

    @property
    @abstractmethod
    def student_id(self) -> str:
        """Идентификатор студента, к которому относится событие."""

    @abstractmethod
    def describe(self) -> str:
        """Человекочитаемое описание события."""


class SubmissionEvent(CourseEvent):
    """Сдача лабораторной работы. Содержит объект Submission (композиция)."""

    def __init__(self, submission: Submission, created_at: datetime | None = None) -> None:
        super().__init__(created_at)
        self._submission = submission

    @property
    def student_id(self) -> str:
        return self._submission.student_id

    @property
    def submission(self) -> Submission:
        """Сдача, к которой относится событие."""
        return self._submission

    @property
    def score(self) -> float:
        """Результат сдачи."""
        return self._submission.score

    def describe(self) -> str:
        s = self._submission
        return f"{s.student_id} сдал(а) {s.laboratory_id}, попытка {s.attempt}, балл {s.score:g}"


class AttendanceEvent(CourseEvent):
    """Посещение (или пропуск) занятия."""

    def __init__(self, student_id: str, lesson: str, present: bool = True,
                 created_at: datetime | None = None) -> None:
        super().__init__(created_at)
        self._student_id = student_id
        self._lesson = lesson
        self._present = present

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        status = "присутствовал(а)" if self._present else "отсутствовал(а)"
        return f"{self._student_id} {status} на занятии «{self._lesson}»"


class CommentEvent(CourseEvent):
    """Текстовая обратная связь."""

    def __init__(self, student_id: str, author: str, text: str,
                 created_at: datetime | None = None) -> None:
        super().__init__(created_at)
        self._student_id = student_id
        self._author = author
        self._text = text

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"{self._author} оставил(а) комментарий для {self._student_id}: «{self._text}»"


class DeadlineEvent(CourseEvent):
    """Дедлайн по работе (расширение: render_timeline() не менялась)."""

    def __init__(self, student_id: str, laboratory_id: str, due: datetime,
                 created_at: datetime | None = None) -> None:
        super().__init__(created_at)
        self._student_id = student_id
        self._laboratory_id = laboratory_id
        self._due = due

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"Для {self._student_id} назначен срок сдачи {self._laboratory_id}: {self._due:%d.%m.%Y}"


# ----------------------------------------------------------------------
# Журнал
# ----------------------------------------------------------------------
class CourseJournal:
    """Журнал событий: последовательность в порядке добавления."""

    def __init__(self, events: Iterable[CourseEvent] = ()) -> None:
        self._events: list[CourseEvent] = []
        for event in events:
            self.add(event)

    def add(self, event: CourseEvent) -> None:
        """Добавляет событие в конец журнала."""
        if not isinstance(event, CourseEvent):
            raise TypeError("В журнал можно добавлять только CourseEvent")
        self._events.append(event)

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        return iter(self._events)

    @overload
    def __getitem__(self, index: int) -> CourseEvent: ...
    @overload
    def __getitem__(self, index: slice) -> CourseJournal: ...

    def __getitem__(self, index: int | slice) -> CourseEvent | CourseJournal:
        """Индекс возвращает событие, срез — новый журнал."""
        if isinstance(index, slice):
            return CourseJournal(self._events[index])
        return self._events[index]

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        """Лениво выдаёт события одного студента."""
        for event in self._events:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type[CourseEvent]) -> Iterator[CourseEvent]:
        """Лениво выдаёт события заданного типа (включая подклассы)."""
        for event in self._events:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict[str, Any]:
        """Агрегированные данные; внутренний список не раскрывается."""
        by_type = Counter(type(e).__name__ for e in self._events)
        scores = [e.score for e in self._events if isinstance(e, SubmissionEvent)]
        return {
            "total": len(self._events),
            "by_type": dict(by_type),
            "students": sorted({e.student_id for e in self._events}),
            "average_score": mean(scores) if scores else None,
        }

    def __str__(self) -> str:
        return f"Журнал курса: {len(self._events)} событий"

    def __repr__(self) -> str:
        kinds = ", ".join(f"{k}={v}" for k, v in sorted(Counter(type(e).__name__ for e in self._events).items()))
        return f"CourseJournal(events={len(self._events)}; {kinds})"


# ----------------------------------------------------------------------
# Полиморфная обработка
# ----------------------------------------------------------------------
def render_timeline(events: Iterable[CourseEvent]) -> str:
    """Формирует временную шкалу, вызывая describe() у каждого события.

    Нет проверок isinstance: функция опирается только на общий интерфейс
    CourseEvent (created_at и describe()).
    """
    ordered = sorted(events, key=lambda e: e.created_at)
    return "\n".join(f"[{e.created_at:%d.%m %H:%M}] {e.describe()}" for e in ordered)


# ----------------------------------------------------------------------
# Пользовательские протоколы
# ----------------------------------------------------------------------
class ScoreView:
    """Лениво обходит только результаты событий сдачи.

    __iter__ — генераторная функция, поэтому каждый обход независим,
    а повторный обход возможен.
    """

    def __init__(self, journal: CourseJournal) -> None:
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        for event in self._journal:
            if isinstance(event, SubmissionEvent):
                yield event.score


class FilteredJournalView:
    """Лениво предоставляет только события, подходящие под предикат."""

    def __init__(self, journal: Iterable[CourseEvent], predicate: Callable[[CourseEvent], bool]) -> None:
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        for event in self._journal:
            if self._predicate(event):
                yield event


def is_s001(event: CourseEvent) -> bool:
    """Именованный предикат: событие относится к студенту S001."""
    return event.student_id == "S001"


def build_demo_journal() -> CourseJournal:
    """Собирает демонстрационный журнал: 3 студента, 11 событий."""
    t0 = datetime(2026, 12, 1, 9, 0)

    def at(hours: float) -> datetime:
        return t0 + timedelta(hours=hours)

    journal = CourseJournal()
    journal.add(AttendanceEvent("S001", "Итераторы", True, at(0)))
    journal.add(AttendanceEvent("S002", "Итераторы", True, at(0.1)))
    journal.add(AttendanceEvent("S003", "Итераторы", False, at(0.2)))
    journal.add(SubmissionEvent(Submission("S001", "LR4", 1, 70.0), at(24)))
    journal.add(CommentEvent("S001", "Преподаватель", "Добавьте аннотации типов", at(25)))
    journal.add(SubmissionEvent(Submission("S001", "LR4", 2, 92.0), at(48)))  # вторая попытка
    journal.add(SubmissionEvent(Submission("S002", "LR4", 1, 85.0), at(30)))
    journal.add(CommentEvent("S002", "Преподаватель", "Хорошая работа", at(31)))
    journal.add(SubmissionEvent(Submission("S003", "LR4", 1, 55.0), at(50)))
    journal.add(AttendanceEvent("S001", "Классы", True, at(72)))
    journal.add(AttendanceEvent("S002", "Классы", True, at(72.1)))
    return journal


if __name__ == "__main__":
    journal = build_demo_journal()
    print(str(journal))
    print(repr(journal))

    print("\n--- len / индекс / срез ---")
    print("len(journal) =", len(journal))
    print("journal[0]  :", journal[0].describe())
    print("journal[-1] :", journal[-1].describe())
    sliced = journal[2:5]
    print("journal[2:5] ->", repr(sliced))
    for event in sliced:
        print("   ", event.describe())

    print("\n--- События студента S001 ---")
    for event in journal.events_for_student("S001"):
        print("  ", event.describe())

    print("\n--- События типа SubmissionEvent ---")
    for event in journal.events_by_type(SubmissionEvent):
        print("  ", event.describe())

    print("\n--- Временная шкала ---")
    print(render_timeline(journal))

    print("\n--- summary() ---")
    summary = journal.summary()
    for key, value in summary.items():
        print(f"  {key}: {value}")

    print("\n--- ScoreView ---")
    scores = ScoreView(journal)
    print("Первый обход :", list(scores))
    print("Второй обход :", list(scores))
    values = list(scores)
    print(f"Статистика: n={len(values)}, min={min(values):g}, max={max(values):g}, "
          f"среднее={sum(values) / len(values):.2f}")

    print("\n--- Расширение: DeadlineEvent без изменения render_timeline() ---")
    journal.add(DeadlineEvent("S003", "LR4", datetime(2026, 12, 20), datetime(2026, 12, 4, 12, 0)))
    print(render_timeline(journal.events_by_type(DeadlineEvent)))
    print("Событий в журнале теперь:", len(journal))

    print("\n--- FilteredJournalView ---")
    view_named = FilteredJournalView(journal, is_s001)
    view_lambda = FilteredJournalView(journal, lambda e: isinstance(e, CommentEvent))
    print("Именованная функция (студент S001):")
    for event in view_named:
        print("  ", event.describe())
    print("Lambda (только комментарии):")
    for event in view_lambda:
        print("  ", event.describe())
    print("Повторный обход представления (число событий):",
          len(list(view_named)), "и", len(list(view_named)))

    # Представление ленивое: новые события в журнале сразу видны
    journal.add(CommentEvent("S001", "Преподаватель", "Зачтено", datetime(2026, 12, 5, 10, 0)))
    print("После добавления комментария в журнал, обход lambda-представления:",
          len(list(view_lambda)), "комментария(ев)")

    print("\n--- Неверный тип события ---")
    try:
        journal.add("не событие")  # type: ignore[arg-type]
    except TypeError as exc:
        print("TypeError:", exc)
    try:
        CourseEvent()  # type: ignore[abstract]
    except TypeError as exc:
        print("TypeError:", exc)