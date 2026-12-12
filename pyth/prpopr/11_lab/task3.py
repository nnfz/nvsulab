import cmath


def read_complex(prompt, nonzero=False):
    while True:
        text = input(prompt).strip().replace(" ", "").replace("i", "j").replace(",", ".")
        try:
            value = complex(text)
        except ValueError:
            print("Ошибка ввода! Примеры: 2, -1.5, 3+2j, 4i.")
            continue
        if nonzero and value == 0:
            print("Коэффициент не может быть равен 0!")
            continue
        return value


def fmt(z):
    z = complex(z)
    re = round(z.real, 10) + 0.0
    im = round(z.imag, 10) + 0.0
    sign = "+" if im >= 0 else "-"
    return f"{re:.10g} {sign} {abs(im):.10g}i"


def cube_roots(w):
    w0 = w ** (1 / 3)
    return [w0 * cmath.exp(2j * cmath.pi * k / 3) for k in range(3)]


def cardano_complex(a, b, c, d):
    eps = 1e-12
    p = (3 * a * c - b ** 2) / (3 * a ** 2)
    q = (2 * b ** 3 - 9 * a * b * c + 27 * a ** 2 * d) / (27 * a ** 3)
    root_d = cmath.sqrt((q / 2) ** 2 + (p / 3) ** 3)
    w = -q / 2 + root_d
    if abs(w) < eps:
        w = -q / 2 - root_d
    if abs(w) < eps:
        ys = [0j, 0j, 0j]
    else:
        ys = [u + (-p / (3 * u)) for u in cube_roots(w)]
    shift = b / (3 * a)
    return p, q, [y - shift for y in ys]


def main():
    print("Решение уравнения a*x^3 + b*x^2 + c*x + d = 0 (формула Кардано, комплексные числа)")
    print("Коэффициенты можно вводить в виде 2, -1.5, 3+2j")
    a = read_complex("a = ", nonzero=True)
    b = read_complex("b = ")
    c = read_complex("c = ")
    d = read_complex("d = ")

    p, q, roots = cardano_complex(a, b, c, d)
    print(f"\nКанонический вид: y^3 + ({fmt(p)})*y + ({fmt(q)}) = 0")
    print("Корни уравнения:")
    for i, x in enumerate(roots, 1):
        print(f"x{i} = {fmt(x)}")


if __name__ == "__main__":
    main()
