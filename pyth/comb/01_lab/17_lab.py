from itertools import permutations

num1 = input("fir: ").strip()
num2 = input("sec: ").strip()
target_parity = int(num2) % 2
digits = [d for d in num1 if d.isdigit() and int(d) % 2 == target_parity]
result = set()
if len(digits) >= 4:
    for p in set(permutations(digits, 4)):
        s = "".join(p)
        if s[0] != "0":
            result.add(int(s))
for n in sorted(result):
    print(n)
print("res: ", len(result))
