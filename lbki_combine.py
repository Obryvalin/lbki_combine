# lbki_core.py
import csv
import os

def validate_files(file_list):
    """Проверяет существование файлов и их .csv расширение"""
    valid = []
    errors = []

    for file in file_list:
        if not os.path.exists(file):
            errors.append(f"Файл не найден: {file}")
        elif not file.lower().endswith('.csv'):
            errors.append(f"Не CSV: {file}")
        else:
            valid.append(file)

    return valid, errors


def read_csv_safe(filepath):
    """Безопасно читает CSV, определяет разделитель"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            sample = f.read(1024)
            f.seek(0)
            sniffer = csv.Sniffer()
            delimiter = sniffer.sniff(sample).delimiter

            reader = csv.reader(f, delimiter=delimiter)
            header = next(reader, [])
            rows = list(reader)
            return header, rows, delimiter
    except Exception as e:
        raise RuntimeError(f"Ошибка чтения {filepath}: {e}")


def combine_csv(files, output_path, merge_mode='union'):
    """
    Объединяет CSV.
    merge_mode: 'union' — все колонки, 'intersect' — только общие
    """
    if not files:
        raise ValueError("Нет валидных файлов для объединения")

    headers = []
    all_rows = []
    common_cols = None

    # Читаем заголовки
    for file in files:
        header, _, _ = read_csv_safe(file)
        headers.append(set(header))

    if merge_mode == 'union':
        final_columns = sorted(list(set().union(*headers)))
    elif merge_mode == 'intersect':
        final_columns = sorted(list(set.intersection(*headers))) if headers else []
        if not final_columns:
            raise ValueError("Нет общих колонок между файлами")
    else:
        raise ValueError("merge_mode должен быть 'union' или 'intersect'")

    # Пишем результат
    with open(output_path, 'w', newline='', encoding='utf-8') as out_file:
        writer = csv.DictWriter(out_file, fieldnames=final_columns)
        writer.writeheader()

        for file in files:
            _, rows, _ = read_csv_safe(file)
            header, _, _ = read_csv_safe(file)
            col_map = {h: i for i, h in enumerate(header)}

            for row in rows:
                out_row = {}
                for col in final_columns:
                    if col in col_map:
                        out_row[col] = row[col_map[col]]
                    else:
                        out_row[col] = ''
                writer.writerow(out_row)

    return len(final_columns), sum(len(read_csv_safe(f)[1]) for f in files)

import sys
import argparse

def main():
    # Проверяем, есть ли аргументы после имени скрипта
    if len(sys.argv) > 1 and sys.argv[1] == "--gui":
        from lbki_combine_gui import gui_main
        gui_main()
    else:
        from lbki_combine_cli import cli_main
        cli_main()

if __name__ == "__main__":
    main()