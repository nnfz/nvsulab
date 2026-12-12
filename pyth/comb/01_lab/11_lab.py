num = input()
digits = set(num)
count = 0
for n in range(1000, 10000):
    s = str(n)
    if all(d not in digits for d in s):
        print(n)
        count += 1
print("count: ", count)
