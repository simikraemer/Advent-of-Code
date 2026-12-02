from pathlib import Path
with open(Path(__file__).resolve().parent / "input" / "01.txt", "r") as file:
    lines = file.readlines()

ids = {}

for line in lines:
    id = int(line)
    if id in ids:
        ids[id] += 1
    else:
        ids[id] = 1

# Aufgabe 1

ids_sortiert = sorted(ids, key=ids.get, reverse=True)
result1 = 1
for i in range(3):
    result1 *= ids_sortiert[i]
print(result1)


# Aufgabe 2

ids_sortiert_aberandersrumlmao = sorted(ids, key=ids.get)
result2 = 1
for i in range(3):
    result2 *= ids_sortiert_aberandersrumlmao[i]
print(result2)
