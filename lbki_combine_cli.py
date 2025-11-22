# lbki_cli.py

import argparse
import sys
import glob  # ← для масок
from lbki_combine import combine_csv, validate_files


def expand_wildcards(file_list):
    """Раскрывает маски в список файлов"""
    expanded = []
    for pattern in file_list:
        matches = glob.glob(pattern, recursive=False)
        if not matches:
            print(f"🔍 Маска '{pattern}' не нашла файлов.")
        expanded.extend(matches)
    return list(set(expanded))  # Убираем дубли


def cli_main():
    parser = argparse.ArgumentParser(
        description="LBKI_COMBINE — объединение CSV без лишнего шума"
    )
    parser.add_argument('files', nargs='*', help='CSV файлы или маски (например, data_*.csv)')
    parser.add_argument('-o', '--output', required=True, help='Выходной CSV файл')
    parser.add_argument('--mode', choices=['union', 'intersect'], default='union',
                        help='Режим объединения: union (все колонки) или intersect (только общие)')
    
    args = parser.parse_args(sys.argv[1:])

    # Если нет аргументов — интерактив
    if not args.files:
        print("👉 Аргументы не переданы. Запускаем интерактив...")
        return interactive_mode()

    # Раскрываем маски
    resolved_files = expand_wildcards(args.files)
    if not resolved_files:
        print("❌ Нет файлов по заданным маскам.")
        sys.exit(1)

    # Валидация
    valid_files, errors = validate_files(resolved_files)
    for err in errors:
        print(f"⚠️  {err}")

    if not valid_files:
        print("❌ Нет валидных файлов для обработки.")
        sys.exit(1)

    # Сортировка — как порядок в рюкзаке: предсказуемо
    valid_files.sort()

    # Показ найденных
    print(f"📁 Найдено файлов: {len(valid_files)}")
    for f in valid_files:
        print(f"   → {f}")

    # Объединение
    try:
        cols, rows = combine_csv(valid_files, args.output, args.mode)
        print(f"\n✅ Готово! Сохранено: {args.output}")
        print(f"📊 Колонок: {cols}, Строк данных: {rows}")
    except Exception as e:
        print(f"💥 Ошибка: {e}")
        sys.exit(1)

def interactive_mode():
    print("🔧 Режим: Интерактивное меню LBKI_COMBINE")
    print("-" * 50)

    files = []
    while True:
        path = input("📄 Введите путь к CSV (Enter для завершения): ").strip()
        if not path:
            break
        files.append(path)

    if not files:
        print("❌ Файлы не указаны.")
        return

    output = input("💾 Выходной файл (например, result.csv): ").strip()
    if not output:
        print("❌ Имя выходного файла обязательно.")
        return

    mode = input("🔗 Режим: 1=union (все колонки), 2=intersect (общие) [1]: ").strip()
    mode = 'intersect' if mode == '2' else 'union'

    # Валидация
    valid_files, errors = validate_files(files)
    for err in errors:
        print(f"⚠️  {err}")

    if not valid_files:
        print("❌ Нет валидных файлов.")
        return

    # Объединение
    try:
        cols, rows = combine_csv(valid_files, output, mode)
        print(f"\n✅ Готово! Сохранено в: {output}")
        print(f"📊 Колонок: {cols}, Строк: {rows}")
    except Exception as e:
        print(f"💥 Ошибка: {e}")