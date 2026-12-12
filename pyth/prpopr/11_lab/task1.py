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
        message = "D > 0: уравнение имеет 1 действительный корень (и 2 комплексно-сопряжённых)."
    elif abs(D) <= eps:
        if abs(p) <= eps and abs(q) <= eps:
            ys = [0.0]
            message = "D = 0: уравнение имеет 1 действительный корень кратности 3."
        else:
            u = cbrt(-q / 2)
            ys = [2 * u, -u]
            message = "D = 0: уравнение имеет 2 различных действительных корня (один из них двукратный)."
    else:
        r = 2 * math.sqrt(-p / 3)
        arg = (-q / 2) / math.sqrt(-((p / 3) ** 3))
        arg = max(-1.0, min(1.0, arg))
        phi = math.acos(arg)
        ys = [r * math.cos((phi + 2 * math.pi * k) / 3) for k in range(3)]
        message = "D < 0: уравнение имеет 3 различных действительных корня."

    return p, q, D, message, [y - shift for y in ys]


def main():
    print("Решение уравнения a*x^3 + b*x^2 + c*x + d = 0 (формула Кардано, действительные числа)")
    a = read_float("a = ", nonzero=True)
    b = read_float("b = ")
    c = read_float("c = ")
    d = read_float("d = ")

    p, q, D, message, roots = cardano_real(a, b, c, d)
    print(f"\nКанонический вид: y^3 + ({p:.6g})*y + ({q:.6g}) = 0")
    print(f"Дискриминант D = {D:.6g}")
    print(message)
    for i, x in enumerate(roots, 1):
        print(f"x{i} = {x:.10g}")


if __name__ == "__main__":
    main()
