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

von = "r"
result1 = 0
for letter in line:
    print(letter)
    zu = letter
    result1 += measure_distance(von,zu)
    von = zu
print(result1)