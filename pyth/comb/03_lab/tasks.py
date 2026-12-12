def adjacency_to_incidence(adj, directed):
    n = len(adj)
    edges = []
    for i in range(n):
        for j in range(n):
            if adj[i][j] and (directed or i < j):
                edges.extend([(i, j)] * adj[i][j])
    inc = [[0] * len(edges) for _ in range(n)]
    for e, (u, v) in enumerate(edges):
        if u == v:
            inc[u][e] = 2 if not directed else 1
        elif directed:
            inc[u][e] = 1
            inc[v][e] = -1
        else:
            inc[u][e] = 1
            inc[v][e] = 1
    return inc


def incidence_to_adjacency(inc, directed):
    n = len(inc)
    m = len(inc[0]) if n else 0
    adj = [[0] * n for _ in range(n)]
    for e in range(m):
        col = [inc[v][e] for v in range(n)]
        if directed:
            src = [v for v in range(n) if col[v] == 1]
            dst = [v for v in range(n) if col[v] == -1]
            if len(src) != 1 or len(dst) != 1 or any(c not in (0, 1, -1) for c in col):
                raise ValueError(f"Некорректный столбец {e + 1} для ориентированного графа")
            adj[src[0]][dst[0]] += 1
        else:
            ends = [v for v in range(n) if col[v] == 1]
            if len(ends) != 2 or any(c not in (0, 1) for c in col):
                raise ValueError(f"Некорректный столбец {e + 1} для неориентированного графа")
            adj[ends[0]][ends[1]] += 1
            adj[ends[1]][ends[0]] += 1
    return adj


def parse_matrix(lines):
    matrix = []
    for line in lines:
        line = line.strip()
        if line:
            matrix.append([int(x) for x in line.split()])
    if not matrix:
        raise ValueError("Пустая матрица")
    if any(len(r) != len(matrix[0]) for r in matrix):
        raise ValueError("Строки матрицы разной длины")
    return matrix


def validate_adjacency(adj, directed):
    n = len(adj)
    if any(len(r) != n for r in adj):
        raise ValueError("Матрица смежности должна быть квадратной")
    for i in range(n):
        if adj[i][i]:
            raise ValueError("В простом графе не должно быть петель")
        for j in range(n):
            if adj[i][j] not in (0, 1):
                raise ValueError("В простом графе элементы матрицы смежности равны 0 или 1")
            if not directed and adj[i][j] != adj[j][i]:
                raise ValueError("Матрица смежности неориентированного графа должна быть симметричной")


def format_matrix(m):
    return "\n".join(" ".join(f"{x:2d}" for x in row) for row in m)


def read_input(source):
    if source == "1":
        print("Введите матрицу построчно (числа через пробел), пустая строка — конец:")
        lines = []
        while True:
            try:
                line = input()
            except EOFError:
                break
            if not line.strip():
                break
            lines.append(line)
        return parse_matrix(lines)
    path = input("Путь к входному файлу: ").strip()
    with open(path, encoding="utf-8") as f:
        return parse_matrix(f.readlines())


def write_output(text, target):
    if target == "1":
        print("Результат:")
        print(text)
    else:
        path = input("Путь к выходному файлу: ").strip()
        with open(path, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"Результат записан в {path}")


def choose(prompt, options):
    print(prompt)
    for key, name in options:
        print(f"  {key} - {name}")
    while True:
        answer = input("> ").strip()
        if answer in [k for k, _ in options]:
            return answer
        print("Неверный выбор, повторите")


def main():
    directed = choose("Тип графа:", [("1", "неориентированный"), ("2", "ориентированный")]) == "2"
    kind = choose("Тип исходной матрицы:", [("1", "смежности -> инцидентности"), ("2", "инцидентности -> смежности")])
    source = choose("Формат ввода:", [("1", "консоль"), ("2", "файл")])
    target = choose("Формат вывода:", [("1", "консоль"), ("2", "файл")])
    try:
        matrix = read_input(source)
        if kind == "1":
            validate_adjacency(matrix, directed)
            result = adjacency_to_incidence(matrix, directed)
        else:
            result = incidence_to_adjacency(matrix, directed)
        write_output(format_matrix(result), target)
    except (ValueError, OSError) as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()
