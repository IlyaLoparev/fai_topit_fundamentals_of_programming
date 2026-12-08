"""Задание 4. Модель предметной области: система сдачи лабораторных работ."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterator


@dataclass
class Submission:
    """Одна попытка сдачи лабораторной работы.

    Сравнение (==) выполняется по содержимому всех полей — это даёт dataclass.
    Инварианты проверяются в __post_init__.
    """

    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.student_id, str) or not self.student_id.strip():
            raise ValueError("student_id не может быть пустым")
        if not isinstance(self.laboratory_id, str) or not self.laboratory_id.strip():
            raise ValueError("laboratory_id не может быть пустым")
        if not isinstance(self.attempt, int) or isinstance(self.attempt, bool) or self.attempt <= 0:
            raise ValueError(f"Номер попытки должен быть положительным целым, получено {self.attempt!r}")
        if isinstance(self.score, bool) or not isinstance(self.score, (int, float)):
            raise ValueError(f"Результат должен быть числом, получено {self.score!r}")
        if not 0 <= self.score <= 100:
            raise ValueError(f"Результат должен быть в диапазоне 0..100, получено {self.score}")

    @property
    def sort_key(self) -> tuple[int, float]:
        """Ключ сортировки: сначала номер попытки, затем результат."""
        return (self.attempt, self.score)


class Student:
    """Студент: идентификатор, имя и приватный список сданных работ."""

    _ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{2,20}$")

    def __init__(self, student_id: str, name: str) -> None:
        if not Student.is_valid_student_id(student_id):
            raise ValueError(
                f"Некорректный идентификатор {student_id!r}: "
                "допустимы 2-20 символов (латиница, цифры, _ и -)"
            )
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Имя студента не может быть пустым")
        self._student_id = student_id
        self._name = name.strip()
        self._submissions: list[Submission] = []

    # --- альтернативный конструктор и статический метод ---
    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> Student:
        """Создаёт студента из полного имени, нормализуя пробелы.

        Требует минимум два слова (фамилия и имя).
        """
        parts = full_name.split() if isinstance(full_name, str) else []
        if len(parts) < 2:
            raise ValueError("Полное имя должно содержать минимум два слова")
        return cls(student_id, " ".join(parts))

    @staticmethod
    def is_valid_student_id(student_id: object) -> bool:
        """Проверяет корректность идентификатора (не создавая объекта)."""
        return isinstance(student_id, str) and Student._ID_PATTERN.fullmatch(student_id) is not None

    # --- свойства ---
    @property
    def student_id(self) -> str:
        """Идентификатор студента."""
        return self._student_id

    @property
    def name(self) -> str:
        """Имя студента."""
        return self._name

    @property
    def submissions(self) -> tuple[Submission, ...]:
        """Копия списка работ в виде кортежа: внутренний список снаружи не изменить."""
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        """Средний балл по всем попыткам (0.0, если попыток нет)."""
        if not self._submissions:
            return 0.0
        return sum(s.score for s in self._submissions) / len(self._submissions)

    # --- методы ---
    def add_submission(self, submission: Submission) -> None:
        """Добавляет попытку, проверяя принадлежность и уникальность попытки."""
        if not isinstance(submission, Submission):
            raise TypeError("Ожидался объект Submission")
        if submission.student_id != self._student_id:
            raise ValueError(
                f"Работа студента {submission.student_id!r} не может быть добавлена студенту {self._student_id!r}"
            )
        for existing in self._submissions:
            if (existing.laboratory_id, existing.attempt) == (submission.laboratory_id, submission.attempt):
                raise ValueError(
                    f"Попытка {submission.attempt} по работе {submission.laboratory_id!r} уже существует"
                )
        self._submissions.append(submission)

    def best_score(self, laboratory_id: str) -> float | None:
        """Лучший результат по работе или None, если попыток не было."""
        scores = [s.score for s in self._submissions if s.laboratory_id == laboratory_id]
        return max(scores) if scores else None

    def attempts_count(self, laboratory_id: str) -> int:
        """Число попыток по конкретной работе."""
        return sum(1 for s in self._submissions if s.laboratory_id == laboratory_id)

    def sorted_submissions(self) -> list[Submission]:
        """Отсортированное представление (по попытке, затем по результату).

        Возвращает НОВЫЙ список; внутренний порядок не меняется.
        """
        return sorted(self._submissions, key=lambda s: s.sort_key)

    # --- специальные методы ---
    def __len__(self) -> int:
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        return iter(self._submissions)

    def __str__(self) -> str:
        return (
            f"{self._name} ({self._student_id}): попыток {len(self)}, "
            f"средний балл {self.average_score:.1f}"
        )

    def __repr__(self) -> str:
        return (
            f"Student(student_id={self._student_id!r}, name={self._name!r}, "
            f"submissions={len(self._submissions)})"
        )


class Course:
    """Курс: хранит студентов по идентификатору."""

    def __init__(self, title: str = "Курс") -> None:
        self._title = title
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        """Регистрирует студента (повторная регистрация запрещена)."""
        if not isinstance(student, Student):
            raise TypeError("Ожидался объект Student")
        if student.student_id in self._students:
            raise ValueError(f"Студент {student.student_id!r} уже зарегистрирован")
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        """Возвращает студента или KeyError с понятным сообщением."""
        try:
            return self._students[student_id]
        except KeyError:
            raise KeyError(f"Студент {student_id!r} не найден на курсе") from None

    def submit(self, student_id: str, laboratory_id: str, score: float, comment: str = "") -> Submission:
        """Принимает работу: номер попытки назначается автоматически."""
        student = self.get_student(student_id)
        attempt = student.attempts_count(laboratory_id) + 1
        submission = Submission(student_id, laboratory_id, attempt, score, comment)
        student.add_submission(submission)
        return submission

    def top_students(self, limit: int = 3) -> list[Student]:
        """Лучшие студенты по среднему баллу (при равенстве — по имени)."""
        if not isinstance(limit, int) or limit < 0:
            raise ValueError("limit должен быть неотрицательным целым")
        ranked = sorted(self._students.values(), key=lambda s: (-s.average_score, s.name))
        return ranked[:limit]

    def __contains__(self, student_id: object) -> bool:
        return isinstance(student_id, str) and student_id in self._students

    def __len__(self) -> int:
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        return iter(self._students.values())

    def __repr__(self) -> str:
        return f"Course(title={self._title!r}, students={len(self)})"


if __name__ == "__main__":
    course = Course("Программирование на Python")

    # --- Создание студентов ---
    course.add_student(Student("S001", "Иванов Иван"))
    course.add_student(Student.from_full_name("S002", "  Петрова   Анна  "))
    course.add_student(Student.from_full_name("S003", "Сидоров Пётр"))
    print(repr(course))

    # --- Сдача работ ---
    course.submit("S001", "LR1", 70, "Есть замечания")
    course.submit("S001", "LR1", 90, "Исправлено")
    course.submit("S001", "LR2", 80)
    course.submit("S002", "LR1", 95)
    course.submit("S002", "LR2", 85)
    course.submit("S003", "LR1", 60)

    # --- Проверка стандартных функций ---
    print("\n--- len / iter / in ---")
    print("len(course) =", len(course))
    print("'S001' in course:", "S001" in course)
    print("'S999' in course:", "S999" in course)
    ivanov = course.get_student("S001")
    print("len(ivanov) =", len(ivanov))
    it = iter(ivanov)
    print("next(iter(ivanov)) =", next(it))
    print("Обход студентов курса:")
    for student in course:
        print("  ", student)

    # --- str / repr ---
    print("\n--- str / repr ---")
    print("str :", str(ivanov))
    print("repr:", repr(ivanov))

    # --- Баллы ---
    print("\n--- Баллы ---")
    print("Лучший по LR1 у Иванова:", ivanov.best_score("LR1"))
    print("Лучший по LR9 у Иванова:", ivanov.best_score("LR9"))
    print("Средний балл Иванова   :", round(ivanov.average_score, 2))
    print("Топ-2:")
    for place, student in enumerate(course.top_students(limit=2), start=1):
        print(f"  {place}. {student}")

    # --- Защита внутреннего списка ---
    print("\n--- Защита внутреннего списка ---")
    snapshot = ivanov.submissions
    print("Тип submissions:", type(snapshot).__name__)
    try:
        snapshot.append(None)  # type: ignore[attr-defined]
    except AttributeError as exc:
        print("snapshot.append ->", exc)
    print("После попытки изменения len(ivanov) =", len(ivanov))

    # --- Сравнение и сортировка ---
    print("\n--- Сравнение по содержимому и сортировка ---")
    a = Submission("S001", "LR1", 1, 70.0, "x")
    b = Submission("S001", "LR1", 1, 70.0, "x")
    c = Submission("S001", "LR1", 1, 71.0, "x")
    print("a == b:", a == b, "| a is b:", a is b, "| a == c:", a == c)

    extra = Student("S010", "Тестов Тест")
    for sub in (
        Submission("S010", "LR1", 2, 50),
        Submission("S010", "LR2", 1, 90),
        Submission("S010", "LR1", 1, 70),
        Submission("S010", "LR3", 1, 60),
    ):
        extra.add_submission(sub)
    print("Исходный порядок :", [(s.laboratory_id, s.attempt, s.score) for s in extra])
    print("Отсортированный  :", [(s.laboratory_id, s.attempt, s.score) for s in extra.sorted_submissions()])
    print("Порядок после    :", [(s.laboratory_id, s.attempt, s.score) for s in extra])

    # --- Статический метод ---
    print("\n--- Student.is_valid_student_id ---")
    for sid in ("S001", "", "a", "bad id", "x" * 30):
        print(f"{sid[:12]!r:16} -> {Student.is_valid_student_id(sid)}")

    # --- Нарушения инвариантов ---
    print("\n--- Нарушения инвариантов ---")
    checks = [
        ("пустой student_id", lambda: Submission("", "LR1", 1, 50)),
        ("пустой laboratory_id", lambda: Submission("S001", " ", 1, 50)),
        ("попытка 0", lambda: Submission("S001", "LR1", 0, 50)),
        ("балл 101", lambda: Submission("S001", "LR1", 1, 101)),
        ("балл -1", lambda: Submission("S001", "LR1", 1, -1)),
        ("чужая работа", lambda: ivanov.add_submission(Submission("S002", "LR9", 1, 50))),
        ("дубликат попытки", lambda: ivanov.add_submission(Submission("S001", "LR1", 1, 50))),
        ("повторный студент", lambda: course.add_student(Student("S001", "Другой Студент"))),
        ("неизвестный студент", lambda: course.get_student("S404")),
        ("имя из одного слова", lambda: Student.from_full_name("S020", "Иванов")),
    ]
    for title, action in checks:
        try:
            action()
        except (ValueError, KeyError, TypeError) as exc:
            print(f"{title:22} -> {type(exc).__name__}: {exc}")