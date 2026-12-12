import math


def cbrt(x):
    return math.copysign(abs(x) ** (1 / 3), x)


def read_float(prompt, nonzero=False):
    while True:
        try:
            value = float(input(prompt).replace(",", "."))
        except ValueError:
            print("Ошибка ввода! Введите число.")
            continue
        if nonzero and value == 0:
            print("Коэффициент не может быть равен 0!")
            continue
        return value


def cardano_real(a, b, c, d):
    eps = 1e-12
    p = (3 * a * c - b ** 2) / (3 * a ** 2)
    q = (2 * b ** 3 - 9 * a * b * c + 27 * a ** 2 * d) / (27 * a ** 3)
    D = (q / 2) ** 2 + (p / 3) ** 3
    shift = b / (3 * a)

    if D > eps:
        s = math.sqrt(D)
        ys = [cbrt(-q / 2 + s) + cbrt(-q / 2 - s)]
    elif abs(D) <= eps:
        if abs(p) <= eps and abs(q) <= eps:
            ys = [0.0]
        else:
            u = cbrt(-q / 2)
            ys = [2 * u, -u]
    else:
        r = 2 * math.sqrt(-p / 3)
        arg = (-q / 2) / math.sqrt(-((p / 3) ** 3))
        arg = max(-1.0, min(1.0, arg))
        phi = math.acos(arg)
        ys = [r * math.cos((phi + 2 * math.pi * k) / 3) for k in range(3)]

    return [y - shift for y in ys]


def quadratic_real(b, c, eps=1e-9):
    disc = b * b - 4 * c
    if disc < -eps:
        return []
    s = math.sqrt(max(disc, 0.0))
    return [(-b + s) / 2, (-b - s) / 2]


def ferrari_real(a, b, c, d, e):
    eps = 1e-12
    b1, c1, d1, e1 = b / a, c / a, d / a, e / a
    p = c1 - 3 * b1 ** 2 / 8
    q = d1 - b1 * c1 / 2 + b1 ** 3 / 8
    r = e1 - b1 * d1 / 4 + b1 ** 2 * c1 / 16 - 3 * b1 ** 4 / 256
    shift = b1 / 4

    ys = []
    if abs(q) < eps:
        for w in quadratic_real(p, r):
            if w > eps:
                ys += [math.sqrt(w), -math.sqrt(w)]
            elif abs(w) <= eps:
                ys += [0.0, 0.0]
        z = None
    else:
        z = max(cardano_real(1, -p, -4 * r, 4 * p * r - q * q))
        A = math.sqrt(max(z - p, 0.0))
        B = z / 2 - q / (2 * A)
        C = z / 2 + q / (2 * A)
        ys += quadratic_real(A, B)
        ys += quadratic_real(-A, C)

    return p, q, r, z, [y - shift for y in ys]


def main():
    print("Решение уравнения a*x^4 + b*x^3 + c*x^2 + d*x + e = 0 (метод Феррари, действительные числа)")
    a = read_float("a = ", nonzero=True)
    b = read_float("b = ")
    c = read_float("c = ")
    d = read_float("d = ")
    e = read_float("e = ")

    p, q, r, z, roots = ferrari_real(a, b, c, d, e)
    print(f"\nПриведённый вид: y^4 + ({p:.6g})*y^2 + ({q:.6g})*y + ({r:.6g}) = 0")
    if z is None:
        print("q = 0: уравнение биквадратное, резольвента не требуется.")
    else:
        print(f"Резольвента Феррари: z^3 - ({p:.6g})*z^2 - 4*({r:.6g})*z + (4*({p:.6g})*({r:.6g}) - ({q:.6g})^2) = 0")
        print(f"Выбранный действительный корень резольвенты: z = {z:.10g} (t = z/2 = {z / 2:.10g})")

    print(f"\nКоличество действительных корней (с учётом кратности): {len(roots)}")
    for i, x in enumerate(roots, 1):
        print(f"x{i} = {x:.10g}")


if __name__ == "__main__":
    main()
