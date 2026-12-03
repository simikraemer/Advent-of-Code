koordinaten = []

from pathlib import Path
with open(Path(__file__).resolve().parent / "input" / "03.txt", "r") as file:
    lines = file.readlines()
    länge = len(lines)
    for line in lines:
        line = line.strip()
        breite = len(line)
        koordinaten.append(list(line))

def squarehammer(i,j,koordinaten):
    counter = 0
    i_randdist = länge - i
    j_randdist = breite - j
    randdist = min(i_randdist,j_randdist)
    x=1
    while x < randdist:
        if koordinaten[i+x][j] == "#" and koordinaten[i+x][j+x] == "#" and koordinaten[i][j+x] == "#":
            counter += 1
        x+=1
    return counter 
        
result1 = 0
i = 0
while i < länge:
    j = 0
    while j < breite:
        if koordinaten[i][j] == "#":
            result1 += squarehammer(i,j,koordinaten)
        j += 1
    i += 1

print(result1)

# Aufgabe 2

def squareaufgabe2(i,j,koordinaten):
    counter = 0
    i_randdist = länge - i
    j_randdist = breite - j
    randdist = min(i_randdist,j_randdist)
    x=1
    while x < randdist:
        y = 0
        while y < x:
            if koordinaten[i+y][j] == "#" and koordinaten[i+x][j+y] == "#" and koordinaten[i+x-y][j+x] == "#" and koordinaten[i][j+x-y] == "#":
                counter += 1
            y+=1
        x+=1
    return counter 

result2 = 0
i = 0
while i < länge:
    j = 0
    while j < breite:
        result2 += squareaufgabe2(i,j,koordinaten)
        j += 1
    i += 1

print(result2)