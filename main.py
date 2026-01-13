"""
Меню:
1,2,3 - отчёты, 4 - редактировать, 5 - удалить, 6 - добавить, 7 - выход (сохранение).
Файл базы: tenants.txt
Площади хранятся в сотых (int): 35.40 -> 3540
"""

DB_FILENAME = "tenants.txt"

# ---------- ПЛОЩАДЬ ----------
def parse_area_to_cents(s):
    if s is None:
        raise ValueError("Пустая строка")
    s = s.strip().replace(',', '.')
    if s == "":
        raise ValueError("Пустая строка")
    if s.count('.') > 1:
        raise ValueError("Неверный формат числа")
    if s[0] == '+':
        s = s[1:]
    if s[0] == '-':
        raise ValueError("Ожидается неотрицательное число")
    if '.' in s:
        whole, frac = s.split('.', 1)
    else:
        whole, frac = s, ""
    if whole == "":
        whole = "0"
    if not whole.isdigit():
        raise ValueError("Целая часть должна быть числом")
    if not all(ch.isdigit() for ch in frac):
        raise ValueError("Дробная часть должна содержать только цифры")
    if len(frac) <= 2:
        frac2 = (frac + "00")[:2]
        cents = int(whole) * 100 + int(frac2)
        return cents
    else:
        first_two = frac[:2]
        third = frac[2]
        cents = int(whole) * 100 + int(first_two)
        if int(third) >= 5:
            cents += 1
        return cents

def format_cents(cents):
    whole = cents // 100
    frac = cents % 100
    return "{}.{:02d}".format(whole, frac)

# ---------- СЕРИАЛИЗАЦИЯ ----------
def esc(s):
    if s is None:
        return ""
    return str(s)

def unesc(s):
    return s

def save_db(db, filename=DB_FILENAME):
    try:
        f = open(filename, "w", encoding="utf-8")
        for r in db:
            parts = [
                esc(r['f']), esc(r['i']), esc(r['o']), esc(r['street']),
                str(r['house']), str(r['flat']), str(r['floor']),
                str(r['total_s']), str(r['live_s']), str(r['people']),
                "1" if r['benefit'] else "0"
            ]
            f.write("|".join(parts) + "\n")
        f.close()
        print("База сохранена в", filename)
    except Exception as e:
        print("Ошибка при сохранении:", e)

def load_db(filename=DB_FILENAME):
    db = []
    try:
        f = open(filename, "r", encoding="utf-8")
    except FileNotFoundError:
        return initial_db_25()
    try:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("|")
            if len(parts) != 11:
                continue
            r = {
                'f': unesc(parts[0]),
                'i': unesc(parts[1]),
                'o': unesc(parts[2]),
                'street': unesc(parts[3]),
                'house': int(parts[4]),
                'flat': int(parts[5]),
                'floor': int(parts[6]),
                'total_s': int(parts[7]),
                'live_s': int(parts[8]),
                'people': int(parts[9]),
                'benefit': parts[10] == "1"
            }
            db.append(r)
    except Exception as e:
        print("Ошибка при чтении базы:", e)
    finally:
        try:
            f.close()
        except:
            pass
    if not db:
        return initial_db_25()
    return db

# ---------- ВЫВОД ----------
def fio_short(r):
    return "{} {}.{}.".format(r['f'], r['i'][0] if r['i'] else "?", r['o'][0] if r['o'] else "?")

def format_address(r):
    return "{} д.{} кв.{}".format(r['street'], r['house'], r['flat'])

def print_table(data, title):
    print("\n" + "=" * 110)
    print(title.center(110))
    print("=" * 110)
    header = "{:<3} | {:<25} | {:<30} | {:<3} | {:>7} | {:>7} | {:>6} | {:<4}".format(
        "№", "ФИО", "Адрес", "Эт", "S общ", "S жил", "Проп.", "Льг"
    )
    print(header)
    print("-" * 110)
    for idx, r in enumerate(data, 1):
        s_total = format_cents(r['total_s'])
        s_live = format_cents(r['live_s'])
        ben = "Да" if r['benefit'] else "Нет"
        row = "{:<3} | {:<25} | {:<30} | {:<3} | {:>7} | {:>7} | {:>6} | {:<4}".format(
            idx, fio_short(r), format_address(r), r['floor'], s_total, s_live, r['people'], ben
        )
        print(row)
    print("-" * 110)

# ---------- СРАВНЕНИЕ ДЛЯ СОРТИРОВКИ ----------
def compare_records(r1, r2, mode):
    if mode == 1:
        if r1['people'] < r2['people']:
            return True
        if r1['people'] > r2['people']:
            return False
        a1 = (r1['street'], r1['house'], r1['flat'])
        a2 = (r2['street'], r2['house'], r2['flat'])
        return a1 > a2
    elif mode == 2:
        if r1['floor'] > r2['floor']:
            return True
        if r1['floor'] < r2['floor']:
            return False
        if r1['people'] < r2['people']:
            return True
        if r1['people'] > r2['people']:
            return False
        if r1['total_s'] > r2['total_s']:
            return True
        if r1['total_s'] < r2['total_s']:
            return False
        return False
    elif mode == 3:
        if (not r1['benefit']) and r2['benefit']:
            return False
        if r1['benefit'] and (not r2['benefit']):
            return True
        if r1['total_s'] < r2['total_s']:
            return True
        if r1['total_s'] > r2['total_s']:
            return False
        return False
    else:
        raise ValueError("Unknown mode")

# ---------- СОРТИРОВКА ШЕЛЛА ----------
def shell_sort(data, mode):
    n = len(data)
    gap = n // 2
    while gap > 0:
        i = gap
        while i < n:
            temp = data[i]
            j = i
            while j >= gap and compare_records(data[j - gap], temp, mode):
                data[j] = data[j - gap]
                j -= gap
            data[j] = temp
            i += 1
        gap //= 2
    return data

# ---------- 4-7 и ПРОВЕРКА КОРРЕКТНОСТИ ВВОДА ----------
def input_nonempty(prompt):
    while True:
        s = input(prompt).strip()
        if s != "":
            return s
        print("Поле не может быть пустым.")

def safe_input_int(prompt, allow_empty=False):
    while True:
        s = input(prompt).strip()
        if s == "" and allow_empty:
            return None
        try:
            v = int(s)
            return v
        except:
            print("Ожидается целое число.")

def safe_input_nonneg_int(prompt):
    while True:
        v = safe_input_int(prompt)
        if v < 0:
            print("Ожидается неотрицательное число.")
        else:
            return v

def safe_input_area(prompt):
    while True:
        s = input(prompt).strip()
        try:
            cents = parse_area_to_cents(s)
            return cents
        except ValueError as e:
            print("Ошибка:", e)

def yes_no(prompt):
    while True:
        s = input(prompt + " (1-да / 0-нет): ").strip().lower()
        if s in ("1", "да", "д", "y", "yes"):
            return True
        if s in ("0", "нет", "н", "no", "n"):
            return False
        print("Введите 1 или 0 (да/нет).")

def add_record_interactive(db):
    print("\n-- Добавление записи --")
    f = input_nonempty("Фамилия: ")
    i = input_nonempty("Имя: ")
    o = input_nonempty("Отчество: ")
    street = input_nonempty("Улица: ")
    house = safe_input_nonneg_int("Дом: ")
    flat = safe_input_nonneg_int("Квартира: ")
    floor = safe_input_int("Этаж: ")
    total = safe_input_area("Общая площадь (например 45.50): ")
    live = safe_input_area("Жилая площадь (например 30.00): ")
    people = safe_input_nonneg_int("Кол-во прописанных: ")
    benefit = yes_no("Есть ли льгота?")
    rec = {
        'f': f, 'i': i, 'o': o,
        'street': street, 'house': house, 'flat': flat,
        'floor': floor, 'total_s': total, 'live_s': live,
        'people': people, 'benefit': benefit
    }
    db.append(rec)
    save_db(db)

def choose_record(db, prompt="Выберите номер записи: "):
    if not db:
        print("База пуста.")
        return None
    for idx, r in enumerate(db, 1):
        print("{:>3}. {:<25} | {:<20} | Проп: {:<2}".format(idx, fio_short(r), format_address(r), r['people']))
        if idx >= 50:
            break
    while True:
        v = safe_input_int(prompt)
        if 1 <= v <= len(db):
            return v - 1
        print("Неверный номер.")

def edit_record_interactive(db):
    pos = choose_record(db, "Номер записи для редактирования: ")
    if pos is None:
        return
    r = db[pos]
    print("Оставьте пустым, чтобы не менять.")
    s = input("Фамилия [{}]: ".format(r['f'])).strip()
    if s != "":
        r['f'] = s
    s = input("Имя [{}]: ".format(r['i'])).strip()
    if s != "":
        r['i'] = s
    s = input("Отчество [{}]: ".format(r['o'])).strip()
    if s != "":
        r['o'] = s
    s = input("Улица [{}]: ".format(r['street'])).strip()
    if s != "":
        r['street'] = s
    s = input("Дом [{}]: ".format(r['house'])).strip()
    if s != "":
        try:
            r['house'] = int(s)
        except:
            print("Не изменено (некорректно).")
    s = input("Кв [{}]: ".format(r['flat'])).strip()
    if s != "":
        try:
            r['flat'] = int(s)
        except:
            print("Не изменено (некорректно).")
    s = input("Этаж [{}]: ".format(r['floor'])).strip()
    if s != "":
        try:
            r['floor'] = int(s)
        except:
            print("Не изменено (некорректно).")
    s = input("Общая площадь [{}]: ".format(format_cents(r['total_s']))).strip()
    if s != "":
        try:
            r['total_s'] = parse_area_to_cents(s)
        except ValueError:
            print("Не изменено (некорректно).")
    s = input("Жилая площадь [{}]: ".format(format_cents(r['live_s']))).strip()
    if s != "":
        try:
            r['live_s'] = parse_area_to_cents(s)
        except ValueError:
            print("Не изменено (некорректно).")
    s = input("Прописано [{}]: ".format(r['people'])).strip()
    if s != "":
        try:
            r['people'] = int(s)
        except:
            print("Не изменено (некорректно).")
    s = input("Льгота (1-да/0-нет) [{}]: ".format("1" if r['benefit'] else "0")).strip()
    if s != "":
        if s in ("1","да","д","y","yes"):
            r['benefit'] = True
        elif s in ("0","нет","н","no","n"):
            r['benefit'] = False
        else:
            print("Не изменено (некорректно).")
    save_db(db)

def delete_record_interactive(db):
    pos = choose_record(db, "Номер записи для удаления: ")
    if pos is None:
        return
    r = db[pos]
    ok = yes_no("Подтвердите удаление записи {} {}?".format(r['f'], r['i']))
    if ok:
        db.pop(pos)
        save_db(db)
        print("Удалено.")
    else:
        print("Отмена.")

# ---------- ОТЧЁТЫ ----------
def report_all_sorted(db):
    data = [r.copy() for r in db]
    shell_sort(data, 1)
    print_table(data, "ПОЛНЫЙ СПИСОК (Прописанные ↓, Адрес ↑)")

def report_benefit_sorted(db):
    filtered = [r.copy() for r in db if r['benefit']]
    shell_sort(filtered, 2)
    print_table(filtered, "СПИСОК ЛЬГОТНИКОВ (Этаж ↑, Прописанные ↓, S общ ↑)")

def report_range_sorted(db):
    print("Введите диапазон площадей:")
    n1 = safe_input_area("Начало (S мин): ")
    n2 = safe_input_area("Конец (S макс): ")
    if n1 > n2:
        n1, n2 = n2, n1
    filtered = [r.copy() for r in db if n1 <= r['total_s'] <= n2]
    shell_sort(filtered, 3)
    print_table(filtered, "КВАРТИРЫ S: {} - {} (Льгота ↑, S общ ↓)".format(format_cents(n1), format_cents(n2)))

# ---------- НАЧАЛЬНАЯ БАЗА (25 ЗАПИСЕЙ) ----------
def initial_db_25():
    streets = ["Ленина", "Мира", "Садовая", "Кирова", "Победы"]
    db = []
    for i in range(1, 26):
        total = parse_area_to_cents(str(30 + i * 1.37))
        live = parse_area_to_cents(str(18 + i * 0.95))
        rec = {
            'f': "Фамилия{}".format(i),
            'i': "Имя{}".format(i),
            'o': "Отч{}".format(i),
            'street': streets[i % len(streets)],
            'house': (i % 7) + 1,
            'flat': 100 + i,
            'floor': (i % 9) + 1,
            'total_s': total,
            'live_s': live,
            'people': (i % 5) + 1,
            'benefit': True if i % 3 == 0 else False
        }
        db.append(rec)
    return db

# ---------- МЕНЮ ----------
def main_menu():
    db = load_db()
    while True:
        print("\n=== МЕНЮ: КВАРТИРОСЪЁМЩИК ===")
        print("1) Показать полный список (Прописанные ↓, Адрес ↑)")
        print("2) Показать льготников (Этаж ↑, Прописанные ↓, S общ ↑)")
        print("3) Показать квартиры по диапазону площади (Льгота ↑, S общ ↓)")
        print("4) Редактировать запись")
        print("5) Удалить запись")
        print("6) Добавить запись")
        print("7) Выход (сохранение и завершение)")
        cmd = input("Выберите пункт (1-7): ").strip()
        if cmd == "1":
            report_all_sorted(db)
        elif cmd == "2":
            report_benefit_sorted(db)
        elif cmd == "3":
            report_range_sorted(db)
        elif cmd == "4":
            edit_record_interactive(db)
        elif cmd == "5":
            delete_record_interactive(db)
        elif cmd == "6":
            add_record_interactive(db)
        elif cmd == "7":
            save_db(db)
            print("Выход. База сохранена.")
            break
        else:
            print("Неверная команда.")

if __name__ == "__main__":
    main_menu()
