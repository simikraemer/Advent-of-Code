from pathlib import Path
with open(Path(__file__).resolve().parent / "input" / "02.txt", "r") as file:
    line = file.readline()

def measure_distance(von,zu):
    farbwerte = {"r": 0, "o": 1, "y": 2, "g": 3, "b": 4, "v": 5}

    von = farbwerte[von]
    zu = farbwerte[zu]

    distance = zu - von
    if distance <= 0:
        distance += 6

    return distance

# Aufgabe 1

von = "r"
result1 = 0
for letter in line:
    zu = letter
    result1 += measure_distance(von,zu)
    von = zu
print(result1)

# Aufgabe 2

# Wenn ihr schönen Code wollt, fragt die KI!
newline = ""
for letter in line:
    if letter == "r":
        newline += "r"
for letter in line:
    if letter == "v":
        newline += "v"
for letter in line:
    if letter == "b":
        newline += "b"
for letter in line:
    if letter == "g":
        newline += "g"
for letter in line:
    if letter == "y":
        newline += "y"
for letter in line:
    if letter == "o":
        newline += "o"

print(newline)
von = "r"
result2 = 0
for letter in newline:
    zu = letter
    result2 += measure_distance(von,zu)
    von = zu
print(result2)