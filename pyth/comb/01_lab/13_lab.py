from collections import Counter
from itertools import permutations

word = input().strip()
letters = list(word)
unique = set()
for p in set(permutations(letters)):
    s = "".join(p)
    groups = []
    for c in s:
        if not groups or groups[-1][0] != c:
            groups.append([c, 1])
        else:
            groups[-1][1] += 1
    ok = True
    cnt = Counter(s)
    for c, length in groups:
        if length != cnt[c]:
            ok = False
            break
    if ok:
        unique.add(s)
for w in sorted(unique):
    print(w)
print("count: ", len(unique))
