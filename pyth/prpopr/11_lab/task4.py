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
    return [y - shift for y in ys]


def quadratic_complex(b, c):
    s = cmath.sqrt(b * b - 4 * c)
    return [(-b + s) / 2, (-b - s) / 2]


def ferrari_complex(a, b, c, d, e):
    eps = 1e-12
    b1, c1, d1, e1 = b / a, c / a, d / a, e / a
    p = c1 - 3 * b1 ** 2 / 8
    q = d1 - b1 * c1 / 2 + b1 ** 3 / 8
    r = e1 - b1 * d1 / 4 + b1 ** 2 * c1 / 16 - 3 * b1 ** 4 / 256
    shift = b1 / 4

    ys = []
    z = None
    if abs(q) < eps:
        for w in quadratic_complex(p, r):
            s = cmath.sqrt(w)
            ys += [s, -s]
    else:
        zs = cardano_complex(1, -p, -4 * r, 4 * p * r - q * q)
        z = max(zs, key=lambda t: abs(t - p))
        A = cmath.sqrt(z - p)
        B = z / 2 - q / (2 * A)
        C = z / 2 + q / (2 * A)
        ys += quadratic_complex(A, B)
        ys += quadratic_complex(-A, C)

    return p, q, r, z, [y - shift for y in ys]


def main():
    print("Решение уравнения a*x^4 + b*x^3 + c*x^2 + d*x + e = 0 (метод Феррари, комплексные числа)")
    print("Коэффициенты можно вводить в виде 2, -1.5, 3+2j")
    a = read_complex("a = ", nonzero=True)
    b = read_complex("b = ")
    c = read_complex("c = ")
    d = read_complex("d = ")
    e = read_complex("e = ")

    p, q, r, z, roots = ferrari_complex(a, b, c, d, e)
    print(f"\nПриведённый вид: y^4 + ({fmt(p)})*y^2 + ({fmt(q)})*y + ({fmt(r)}) = 0")
    if z is None:
        print("q = 0: уравнение биквадратное, резольвента не требуется.")
    else:
        print(f"Корень резольвенты Феррари: z = {fmt(z)} (t = z/2 = {fmt(z / 2)})")
    print("Корни уравнения:")
    for i, x in enumerate(roots, 1):
        print(f"x{i} = {fmt(x)}")


if __name__ == "__main__":
    main()
