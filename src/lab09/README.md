# ЛР9 — «База данных» на CSV: CRUD-функции над students.csv и CLI

## Задание А: хранилище и CRUD (`group.py`)

### `ensure_storage` - создание хранилища в формате .csv с заголовком "fio,birthdate,group,gpa"

```python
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
```

### `load_students` - считывание массива студента из .csv файла с проверкой каждого
```python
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
```

### `save_students` - сохранение записей о студентах после проверки в CSV
```python
def save_students(path: str | Path, students: list[dict]) -> None:
    '''
    Целиком перезаписывает файл: заголовок и все записи из списка students,
    используя общую функцию write_csv.
    '''
    for student in students:
        validate_student(student)

    rows = [[student[field] for field in STUDENT_FIELDS] for student in students]
    write_csv(rows, path, header=STUDENT_FIELDS)
```

### `add_student` - добавление новой записи в конце базы данных
```python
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
```

### `list_students` - считывание в список студентов из CSV, сортировка по желанию.
```python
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
```

### `find_students` - поиск студентов, в ФИО которых есть переданная подстрока (без учёта регистра)
```python
def find_students(path: str | Path, substr: str) -> list[dict]:
    '''
    Поиск записей, в ФИО которых входит аргумент-подстрока "substr" (без учёта регистра).
    '''
    students_for_find = load_students(Path(path))
    return [rec for rec in students_for_find if substr.lower() in rec["fio"].lower()]
```

### `remove_student` - удаление записей с переданным ФИО, вывод количества удалённых записей
```python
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
```

### `update_student` - обновление данных первой в файле записи с переданным ФИО
```python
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
```


## Задание B - CLI (`cli_students.py`)

```python
import argparse
import sys
from src.lab08.models import make_student, format_student
from src.lab09.group import add_student, list_students, find_students, remove_student, update_student, stats

DEFAULT_DB = "data/lab09/students.csv"

def add_db_argument(parser: argparse.ArgumentParser) -> None:
    '''
    Добавляет подкоманде общий параметр --db (путь к CSV-хранилищу).
    '''
    parser.add_argument("--db", default=DEFAULT_DB, help=f"путь к CSV-хранилищу (по умолчанию {DEFAULT_DB})")

def build_parser() -> argparse.ArgumentParser:
    """
    Создаёт парсер с подкомандами add, list, find, remove, update.
    Параметр --db есть у каждой подкоманды и пишется после её названия.
    """
    parser = argparse.ArgumentParser(description="Учёт студентов в CSV-файле: добавление, список, поиск, удаление, обновление")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="добавить студента", description="Добавляет студента в хранилище.")
    add_db_argument(p_add)
    p_add.add_argument("--fio", required=True, help="ФИО (непустая строка)")
    p_add.add_argument("--birthdate", required=True, help="дата рождения в формате YYYY-MM-DD")
    p_add.add_argument("--group", required=True, help="группа строкой")
    p_add.add_argument("--gpa", type=float, required=True, help="средний балл от 0.0 до 5.0")

    p_list = sub.add_parser("list", help="показать всех студентов", description="Выводит студентов по одному на строку.")
    add_db_argument(p_list)
    p_list.add_argument("--sort", choices=["fio", "gpa"], help="сортировать по ФИО или по среднему баллу")

    p_find = sub.add_parser("find", help="найти студентов по части ФИО", description="Ищет подстроку в ФИО без учёта регистра.")
    add_db_argument(p_find)
    p_find.add_argument("--q", required=True, help="подстрока для поиска в ФИО")

    p_remove = sub.add_parser("remove", help="удалить студента по ФИО", description="Удаляет все записи с заданным ФИО.")
    add_db_argument(p_remove)
    p_remove.add_argument("--fio", required=True, help="ФИО студента (точное совпадение)")

    p_update = sub.add_parser("update", help="обновить данные студента", description="Обновляет указанные поля первой записи с заданным ФИО.")
    add_db_argument(p_update)
    p_update.add_argument("--fio", required=True, help="ФИО студента (точное совпадение)")
    p_update.add_argument("--birthdate", help="новая дата рождения YYYY-MM-DD")
    p_update.add_argument("--group", help="новая группа")
    p_update.add_argument("--gpa", type=float, help="новый средний балл")

    return parser


def run_command(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    """Выполняет подкоманду."""
    if args.command == "add":
        student = make_student(args.fio, args.birthdate, args.group, args.gpa)
        add_student(args.db, student)
        print(f"Добавлен: {format_student(student)}")

    elif args.command == "list":
        students = list_students(args.db, args.sort)
        if not students:
            print("Студентов нет.")
        for student in students:
            print(format_student(student))

    elif args.command == "find":
        students = find_students(args.db, args.q)
        if not students:
            print("Ничего не найдено.")
        for student in students:
            print(format_student(student))

    elif args.command == "remove":
        removed = remove_student(args.db, args.fio)
        print(f"Удалено записей: {removed}")

    elif args.command == "update":
        fields = {}
        if args.birthdate is not None:
            fields["birthdate"] = args.birthdate
        if args.group is not None:
            fields["group"] = args.group
        if args.gpa is not None:
            fields["gpa"] = args.gpa

        if not fields:
            parser.error("укажите хотя бы одно поле для обновления: --birthdate, --group или --gpa")

        if update_student(args.db, args.fio, **fields):
            print(f"Обновлено: {args.fio}")
        else:
            print(f"Ошибка: студент не найден: {args.fio}", file=sys.stderr)
            sys.exit(1)

def main():
    parser = build_parser()
    args = parser.parse_args()

    try:
        run_command(parser, args)
    except (ValueError, TypeError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
```

Пример работы CLI:

![](../../images/lab09/cli_test.png)

Пример ошибки в CLI:

![](../../images/lab09/cli_error.png)