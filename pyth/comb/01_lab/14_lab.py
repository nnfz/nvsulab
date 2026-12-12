from itertools import permutations

num = input().strip()
digits = [int(d) for d in num if d.isdigit()]
evens = [d for d in digits if d % 2 == 0]
odds = [d for d in digits if d % 2 == 1]
result = set()
if len(evens) + len(odds) >= 4:
    for e_len in range(0, min(4, len(evens)) + 1):
        o_len = 4 - e_len
        if o_len <= len(odds):
            for pe in set(permutations(evens, e_len)):
                for po in set(permutations(odds, o_len)):
                    for comb in set(permutations(pe + po)):
                        s = "".join(map(str, comb))
                        if (
                            s[0] != "0"
                            and all(int(s[i]) % 2 == 0 for i in range(e_len))
                            and all(int(s[i]) % 2 == 1 for i in range(e_len, 4))
                        ):
                            result.add(int(s))
for n in sorted(result):
    print(n)
print("count: ", len(result))
