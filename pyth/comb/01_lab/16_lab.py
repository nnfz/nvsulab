from itertools import permutations

s = input().strip()
digits = [c for c in s if c.isdigit()]
letters = [c for c in s if c.isalpha()]
result = set()
for d_len in range(0, len(digits) + 1):
    l_len = len(s) - d_len
    if l_len <= len(letters) and d_len <= len(digits):
        for pd in set(permutations(digits, d_len)):
            for pl in set(permutations(letters, l_len)):
                word = "".join(pd) + "".join(pl)
                result.add(word)
for w in sorted(result):
    print(w)
print("res: ", len(result))
