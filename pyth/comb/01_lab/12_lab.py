from itertools import permutations

a = input("fir: ")
b = input("sec: ")
digits_a = list(a)
digits_b = list(b)
result = set()
for da in set(permutations(digits_a, 2)):
    for db in set(permutations(digits_b, 2)):
        for comb in set(permutations(da + db)):
            num = "".join(comb)
            if num[0] != "0":
                result.add(int(num))
for n in sorted(result):
    print(n)
print("res: ", len(result))
