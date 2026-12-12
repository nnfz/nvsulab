import sqlite3

DB_NAME = "lab_sqlite.db"


def print_table(rows, headers):
    widths = [len(h) for h in headers]
    for row in rows:
        for i, value in enumerate(row):
            widths[i] = max(widths[i], len(str(value)))
    line = "-+-".join("-" * w for w in widths)
    print(" | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)))
    print(line)
    for row in rows:
        print(" | ".join(str(v).ljust(widths[i]) for i, v in enumerate(row)))
    print()


def task_employees(conn):
    print("=" * 60)
    print("ЗАДАЧА 1: таблица employees")
    print("=" * 60)
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS employees")
    cur.execute(
        """
        CREATE TABLE employees (
            employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name  TEXT NOT NULL,
            last_name   TEXT NOT NULL,
            salary      REAL NOT NULL
        )
        """
    )

    print("1. Добавление сотрудников")
    employees = [
        ("Иван", "Петров", 55000.0),
        ("Анна", "Смирнова", 72000.0),
        ("Сергей", "Кузнецов", 48000.0),
    ]
    cur.executemany(
        "INSERT INTO employees (first_name, last_name, salary) VALUES (?, ?, ?)",
        employees,
    )
    conn.commit()
    print(f"Добавлено сотрудников: {cur.rowcount}\n")

    print("2. Список всех сотрудников")
    cur.execute("SELECT employee_id, first_name, last_name, salary FROM employees")
    print_table(cur.fetchall(), ["employee_id", "first_name", "last_name", "salary"])

    print("3. Повышение зарплаты на 10% (Анна Смирнова)")
    cur.execute(
        "UPDATE employees SET salary = ROUND(salary * 1.10, 2) WHERE last_name = ?",
        ("Смирнова",),
    )
    conn.commit()
    cur.execute(
        "SELECT employee_id, first_name, last_name, salary FROM employees WHERE last_name = ?",
        ("Смирнова",),
    )
    print_table(cur.fetchall(), ["employee_id", "first_name", "last_name", "salary"])

    print("4. Поиск сотрудника по фамилии «Кузнецов»")
    cur.execute(
        "SELECT employee_id, first_name, last_name, salary FROM employees WHERE last_name = ?",
        ("Кузнецов",),
    )
    found = cur.fetchall()
    if found:
        print_table(found, ["employee_id", "first_name", "last_name", "salary"])
    else:
        print("Сотрудник не найден\n")

    print("5. Удаление сотрудника с минимальной зарплатой")
    cur.execute("SELECT first_name, last_name, salary FROM employees ORDER BY salary ASC LIMIT 1")
    lowest = cur.fetchone()
    print(f"Будет удалён: {lowest[0]} {lowest[1]} (зарплата {lowest[2]})")
    cur.execute("DELETE FROM employees WHERE salary = (SELECT MIN(salary) FROM employees)")
    conn.commit()
    print(f"Удалено строк: {cur.rowcount}\n")
    cur.execute("SELECT employee_id, first_name, last_name, salary FROM employees")
    print_table(cur.fetchall(), ["employee_id", "first_name", "last_name", "salary"])


def task_books(conn):
    print("=" * 60)
    print("ЗАДАЧА 2: таблица books")
    print("=" * 60)
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS books")
    cur.execute(
        """
        CREATE TABLE books (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            title          TEXT NOT NULL,
            author         TEXT NOT NULL,
            year_published INTEGER NOT NULL
        )
        """
    )

    print("1. Добавление книг")
    books = [
        ("Война и мир", "Лев Толстой", 1869),
        ("Преступление и наказание", "Фёдор Достоевский", 1866),
        ("Мастер и Маргарита", "Михаил Булгаков", 1967),
        ("Анна Каренина", "Лев Толстой", 1877),
        ("Идиот", "Фёдор Достоевский", 1869),
        ("Отцы и дети", "Иван Тургенев", 1862),
    ]
    cur.executemany(
        "INSERT INTO books (title, author, year_published) VALUES (?, ?, ?)", books
    )
    conn.commit()
    print(f"Добавлено книг: {cur.rowcount}\n")

    print("2. Все книги")
    cur.execute("SELECT id, title, author, year_published FROM books ORDER BY id")
    print_table(cur.fetchall(), ["id", "title", "author", "year_published"])

    print("3. Поиск по фрагменту названия «война»")
    conn.create_function("py_lower", 1, lambda s: s.lower() if s is not None else None)
    fragment = "%" + "война".lower() + "%"
    cur.execute(
        "SELECT id, title, author, year_published FROM books WHERE py_lower(title) LIKE ?",
        (fragment,),
    )
    found = cur.fetchall()
    if found:
        print_table(found, ["id", "title", "author", "year_published"])
    else:
        print("Книги не найдены\n")

    print("4. Исправление года издания («Мастер и Маргарита»: 1967 -> 1966)")
    cur.execute(
        "UPDATE books SET year_published = ? WHERE title = ?",
        (1966, "Мастер и Маргарита"),
    )
    conn.commit()
    cur.execute(
        "SELECT id, title, author, year_published FROM books WHERE title = ?",
        ("Мастер и Маргарита",),
    )
    print_table(cur.fetchall(), ["id", "title", "author", "year_published"])

    print("5. Количество книг по годам издания")
    cur.execute(
        """
        SELECT year_published, COUNT(*) AS books_count
        FROM books
        GROUP BY year_published
        ORDER BY year_published
        """
    )
    print_table(cur.fetchall(), ["year_published", "books_count"])


def main():
    conn = sqlite3.connect(DB_NAME)
    try:
        task_employees(conn)
        task_books(conn)
    finally:
        conn.close()
        print("Соединение с базой данных закрыто")


if __name__ == "__main__":
    main()

#vorposi
# 1 СУБД - система управления базами данных
# 2 Есть пять классов хранения:
#   NULL — отсутствие значения.
#   INTEGER — целые числа
#   REAL — числа с плавающей точкой
#   TEXT — строки
#   BLOB — двоичные данные
#   SQLite использует динамическую типизацию: тип привязан к значению, а не к столбцу
# 3 INSERT и UPDATE. INSERT добавляет новые строки в таблицу. UPDATE изменяет значения в уже существующих строках
# 4 commit() подтверждает транзакцию и сохраняет изменения (INSERT, UPDATE, DELETE) в файле базы
# 5 Закрытие соединения выполняется методом conn.close() у объекта соединения
