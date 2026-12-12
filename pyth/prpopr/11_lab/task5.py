import sympy as sp
from sympy.polys.polytools import Poly

x = sp.Symbol('x')

print("Введите коэффициенты для уравнения 5-й степени вида:")
print("a5*x^5 + a4*x^4 + a3*x^3 + a2*x^2 + a1*x + a0 = 0")

coeffs = []
for i in range(5, -1, -1):
    while True:
        try:
            val = sp.Rational(input(f"Введите коэффициент a{i}: ").strip().replace(",", "."))
            coeffs.append(val)
            break
        except (ValueError, TypeError, sp.SympifyError):
            print("Ошибка ввода! Пожалуйста, введите число.")

f = sum(coeffs[k] * x ** (5 - k) for k in range(6))

print("\n" + "=" * 50)
print(f"Исследуемый полином: {f} = 0")
print("=" * 50)

try:
    poly = Poly(f, x, domain='Q')

    if poly.is_zero:
        print("Внимание! Все коэффициенты равны 0, полином тождественно равен нулю.")
    elif poly.degree() < 5:
        print("Внимание! Степень полинома меньше 5. Данное уравнение всегда разрешимо в радикалах, используйте методы Кардано или Феррари.")
        print(f"Фактическая степень полинома: {poly.degree()}")
    else:
        const_factor, factors_list = poly.factor_list()
        print("Разложение полинома на неприводимые множители:")
        full_factor_expr = const_factor
        for f_poly, pow_val in factors_list:
            full_factor_expr *= (f_poly.as_expr() ** pow_val)
        print(f"{full_factor_expr} = 0")

        is_entire_equation_solvable = True

        for f_poly, pow_val in factors_list:
            deg = f_poly.degree()
            print(f"\nАнализ множителя: {f_poly.as_expr()} (Степень: {deg})")

            if deg <= 4:
                print("Множитель имеет степень <= 4, следовательно, он всегда разрешим.")
            else:
                try:
                    galois_grp, _ = f_poly.galois_group()
                    print(f"Группа Галуа этого множителя: {galois_grp}")
                    if not galois_grp.is_solvable:
                        is_entire_equation_solvable = False
                        print("Данная группа Галуа НЕРАЗРЕШИМА.")
                    else:
                        print("Данная группа Галуа РАЗРЕШИМА.")
                except Exception as e:
                    print(f"Не удалось вычислить группу Галуа для этого компонента: {e}")
                    is_entire_equation_solvable = False

        print("\n" + "=" * 50)
        if is_entire_equation_solvable:
            print("ИТОГОВЫЙ ВЕРДИКТ: Уравнение МОЖНО решить в радикалах.")
            print("Поиск точных корней...")
            try:
                roots = sp.solve(f, x)
                for idx, r in enumerate(roots, 1):
                    print(f"x{idx} = {r}")
            except NotImplementedError:
                print("Символьное вычисление слишком сложное. Выводим значения через nroots:")
                roots = poly.nroots()
                for idx, r in enumerate(roots, 1):
                    print(f"x{idx} = {r}")
        else:
            print("ИТОГОВЫЙ ВЕРДИКТ: Уравнение НЕВОЗМОЖНО решить в радикалах в общем виде.")
            print("Вычисление приближенных (численных) корней:")
            roots = poly.nroots()
            for idx, r in enumerate(roots, 1):
                print(f"x{idx} = {complex(sp.N(r, 4))}")
except Exception as e:
    print(f"Ошибка общего анализа: {e}")
