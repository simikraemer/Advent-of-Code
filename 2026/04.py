from itertools import product
from pathlib import Path
with open(Path(__file__).resolve().parent / "input" / "04.txt", "r") as file:
    lines = file.readlines()

def checkrepeat(cut,line):
    farben = ["r","o","y","g","b","v"]
    rep = False
    count = 0
    for cutk in product(farben, repeat=cut.count("?")):
        cutk = cut.replace("?", "{}").format(*cutk)
        #print(f"{cutk} {(cutk * (len(line) // len(cutk) + 1))[:len(line)]} {line}")   
        vergleich = (cutk * (len(line) // len(cutk) + 1))[:len(line)]
        
        match = True
        for i in range(len(line)):
            if line[i] != vergleich[i] and line[i] != "?":
                match = False
                break

        if match == True:
            #print(f"yippie {cutk} länge: {len(cutk)}")
            rep = True
            count = len(cutk)
    return rep, count

result1 = 0
for line in lines:
    #print(f"\nLinie {line}")
    line = line.strip()
    rep = False
    while rep == False:
        i=0
        while i < len(line) and rep == False:
            #print(line[0:i+1])
            cut = line[0:i+1]
            rep, count = checkrepeat(cut,line)
            result1 += count
            i+=1
        rep = True

print(result1)

# Aufgabe 2

def modulo(cut,line):
    rep = False
    count = 0
    modul = []
    for i in range(len(cut)):
        modul.append([])

    for i, letter in enumerate(line):
        #print(i)
        #print(line[i])
        #print(i % len(cut))
        #print("")
        modul[i % len(cut)].append(letter)
    
    #print(modul)
    match = True
    for stelle in modul:
        if len(set(stelle) - {"?"}) > 1:
            match = False
            break

    if match == True:
        rep = True
        count = len(cut)

    return rep, count

    
code=""
for line in lines:
    code += line.strip()

result2 = 0

rep = False
while rep == False:
    i=0
    while i < len(code) and rep == False:
        #print(code[0:i+1])
        cut = code[0:i+1]
        rep, count = modulo(cut,code)
        result2 += count
        i+=1
    rep = True

print(result2)