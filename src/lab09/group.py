from pathlib import Path
import csv
from src.lab04.io_txt_csv import write_csv
from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student


def ensure_storage(path: str | Path) -> None:
    '''
    Создание CSV-файла с заголовком для хранения записей о студентах, если таковой ещё не создан.
    '''
    path = Path(path)

    if path.suffix != ".csv":
        raise ValueError("Файл должен быть в .csv формате")

    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(",".join(STUDENT_FIELDS), encoding="utf-8")

def load_students(path: str | Path) -> list[dict]:
    '''
    Прочтение записей из CSV-файла, валидация каждой записи и создание списка с записями о студентах.
    Каждая строка проходит через student_from_dict из ЛР8: значения
    приводятся к нужным типам и проверяются.
    Если хранилища ещё нет, оно создаётся (пустое, только с заголовком).

    ValueError, если:
    - в файле нет заголовка или он не равен fio,birthdate,group,gpa
      (отсутствующие или лишние колонки);
    - в какой-то строке больше значений, чем колонок;
    - какая-то строка не проходит валидацию (в сообщении номер строки файла).
    '''
    ensure_storage(path)

    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)

        if reader.fieldnames is None:
            raise ValueError(f"Отсутствует заголовок в файле {path}")

        if tuple(reader.fieldnames) != STUDENT_FIELDS:
            raise ValueError(f"Неверный заголовок в файле {path}, должно быть: {STUDENT_FIELDS}")

        students = []
        for number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"В строке {number} файла {path} больше значений, чем колонок")

            try:
                students.append(student_from_dict(row))
            except (ValueError, TypeError) as e:
                raise ValueError(f"Строка {number} файла {path}: {e}") from e

    return students

def save_students(path: str | Path, students: list[dict]) -> None:
    '''
    Целиком перезаписывает файл: заголовок и все записи из списка students,
    используя общую функцию write_csv.
    '''
    for student in students:
        validate_student(student)

    rows = [[student[field] for field in STUDENT_FIELDS] for student in students]
    write_csv(rows, path, header=STUDENT_FIELDS)

def add_student(path: str | Path, student: dict) -> None:
    '''
    Добавляет студента в конец файла. Запись сначала валидируется:
    если она некорректна, ValueError/TypeError и файл не меняется.
    '''
    validate_student(student)

    already_students = load_students(Path(path))
    for rec in already_students:
        if rec["fio"] == student["fio"]:
            raise ValueError("Уже есть этот студент в базе данных")
    already_students.append(student)
    save_students(path, already_students)

def list_students(path: str | Path, sort_by = None) -> list[dict]:
    '''
    Сортировка записей по параметру sort_by ∈ {None, "fio", "gpa"}.
    None - порядок из файла.
    "fio" - по ФИО в алфавитном порядке.
    "gpa" - по возрастанию среднего балла.
    Если другие значения sort_by - ValueError.
    '''
    if sort_by not in {None, "fio", "gpa"}:
        raise ValueError(f'{sort_by} не является параметром для сортировки')
    students_for_sort = load_students(Path(path))
    return sorted(students_for_sort, key= lambda x: x[sort_by])

def find_students(path: str | Path, substr: str) -> list[dict]:
    '''
    Поиск записей, в ФИО которых входит аргумент-подстрока "substr" (без учёта регистра).
    '''
    students_for_find = load_students(Path(path))
    return [rec for rec in students_for_find if substr.lower() in rec["fio"].lower()]

def remove_student(path: str | Path, fio: str) -> int:
    '''
    Удаление всех записей, ФИО которых равно "fio".
    Возвращает количество удалённых записей
    '''
    students_for_remove = load_students(Path(path))
    counter = 0
    for number, rec in enumerate(students_for_remove):
        if rec["fio"] == fio:
            students_for_remove.pop(number)
            counter += 1
    save_students(path, students_for_remove)
    return counter

def update_student(path: str | Path, fio: str, **fields) -> bool:
    '''
    Обновление записи первого студента с ФИО = "fio".
    Пример: update_student(path, "Иванов Иван", gpa=4.5, group="БИВТ-26-6-4").

    Неизвестный ключ - KeyError;
    Результат валидируется;
    Возвращает True, если запись найдена и обновлена, иначе False.
    '''

    for key in fields:
        if key not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестный ключ: {key}")

    students = load_students(Path(path))

    for number, rec in enumerate(students):
        if rec["fio"] == fio:
            updated = dict(rec)
            updated.update(fields)
            validate_student(updated)

            students[number] = updated
            save_students(Path(path), students)
            return True

    return False

def stats(path: str | Path) -> dict:
    students = load_students(Path(path))
    counter = len(students)
    min_gpa, max_gpa = min([rec["gpa"] for rec in students]), max([rec["gpa"] for rec in students])
    avg_gpa = sum([rec["gpa"] for rec in students]) / counter
    sorted_by_gpa_students = list_students(Path(path), sort_by="gpa")[::-1]
    all_groups = set([rec["group"] for rec in students])

    return {
        "count": counter,
        "min_gpa": min_gpa,
        "max_gpa": max_gpa,
        "avg_gpa": avg_gpa,
        "groups": {gr: len([rec for rec in students if rec['group'] == gr]) for gr in all_groups},
        "top_5_students": sorted_by_gpa_students[:5]
    }

