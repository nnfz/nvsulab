num = input()
even_digits = set(d for d in num if d.isdigit() and int(d) % 2 == 0)
count = 0
for n in range(1000, 10000):
    s = str(n)
    if all(d not in even_digits for d in s):
        print(n)
        count += 1
print("count: ", count)
