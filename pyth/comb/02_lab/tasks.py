import os
from math import comb
from collections import Counter


def task1(limit):
    s = 0
    while True:
        for k in range(0, s // 2 + 1):
            n = s - k
            if comb(n, k) > limit:
                return n, k
        s += 1


def pascal(n):
    rows = [[1]]
    for _ in range(n):
        p = rows[-1]
        rows.append([1] + [p[i] + p[i + 1] for i in range(len(p) - 1)] + [1])
    return rows


def task2(n):
    for r in pascal(n):
        print(*r)


def task3(nums, target):
    reach = [{nums[0]}]
    for x in nums[1:]:
        reach.append({s + x for s in reach[-1]} | {s - x for s in reach[-1]})
    if target not in reach[-1]:
        return None
    signs, cur = [], target
    for i in range(len(nums) - 1, 0, -1):
        if cur - nums[i] in reach[i - 1]:
            signs.append('+'); cur -= nums[i]
        else:
            signs.append('-'); cur += nums[i]
    signs.reverse()
    out = str(nums[0])
    for s, x in zip(signs, nums[1:]):
        out += f" {s} {x}"
    return out + f" = {target}"


def task4(n):
    for i, r in enumerate(pascal(n - 1)):
        print(' ' * (n - 1 - i) + ' '.join('*' if v % 2 else ' ' for v in r))


def task5(n):
    terms = []
    for i in range(n + 1):
        c = comb(n, i)
        a, b = n - i, i
        parts = []
        if c != 1:
            parts.append(str(c))
        if a:
            parts.append('a' if a == 1 else f'a^{a}')
        if b:
            parts.append('b' if b == 1 else f'b^{b}')
        terms.append(' '.join(parts) if parts else '1')
    print(f"(a + b)^{n} = " + ' + '.join(terms))


def task6(word, dict_path):
    letters = Counter(word.lower())
    res = set()
    with open(dict_path, encoding='utf-8') as f:
        for line in f:
            w = line.strip().lower()
            if len(w) >= 2 and not (Counter(w) - letters):
                res.add(w)
    return sorted(res, key=lambda w: (-len(w), w))


if __name__ == '__main__':
    print("Задание 1: C(n,k) > X"); X = int(input("X = "))
    n, k = task1(X); print(f"n = {n}, k = {k}, C = {comb(n, k)}")
    print("\nЗадание 2"); task2(int(input("n = ")))
    print("\nЗадание 3")
    nums = list(map(int, input("числа через пробел: ").split()))
    t = int(input("цель: "))
    r = task3(nums, t); print(r if r else "Невозможно")
    print("\nЗадание 4"); task4(int(input("n = ")))
    print("\nЗадание 5"); task5(int(input("n = ")))
    print("\nЗадание 6")
    w = input("слово: ")
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "russian_nouns.txt")
    for x in task6(w, p): print(x)
