from src.lab08.models import student_to_dict, student_from_dict
from src.lab04.io_txt_csv import ensure_parent_dir
from pathlib import Path
import json
import csv

def students_to_json(students: list[dict], path: str | Path) -> None:
    '''
    Запись списка студентов в .json файл.
    '''
    data = [student_to_dict(s) for s in students]
    final_path = Path(path)
    if final_path.suffix != '.json': raise ValueError('Файл для результата должен быть в формате ".json"')
    ensure_parent_dir(final_path)

    with open(final_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def students_from_json(path: str | Path) -> list[dict]:
    '''
    Преобразование .json файла в список студентов.
    '''
    final_path = Path(path)
    if final_path.suffix != '.json': raise ValueError('Файл для обработки должен быть в формате ".json"')
    with open(final_path, 'r', encoding='utf-8') as f:
        students = json.load(f)

    checked_students = []
    for i, st in enumerate(students):
        try:
            checked_students.append(student_from_dict(st))
        except ValueError as e:
            raise ValueError(f'Ошибка в записи №{i + 1}: {e}')
    return checked_students


if __name__=="__main__":
    input_file = "data/lab08/students_input.json"
    bad_file = "data/lab08/students_bad.json"
    output_file = "data/lab08/students_output.json"

    print(f"1) Чтение из {input_file} и сохранение в {output_file}:")
    try:
        students_list = students_from_json(input_file)
        print(f"Успешно загружено записей: {len(students_list)}")
        students_to_json(students_list, output_file)
    except Exception as e:
        print(f"Ошибка: {e}")

    print(f"2) Попытка загрузить файл {bad_file} с битыми записями:")
    try:
        students_from_json(bad_file)
    except ValueError as e:
        print(f"Ошибка: {e}")

