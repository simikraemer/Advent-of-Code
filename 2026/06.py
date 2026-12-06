from pathlib import Path
with open(Path(__file__).resolve().parent / "input" / "06.txt", "r") as file:
    lines = file.readlines()

paarungen = []
for line in lines:
    line = line.strip()
    splitted = line.split("-")
    i=0
    x = int(splitted[0])
    zu = splitted[1].split(",")
    for val in zu:
        y = int(val)
        paarungen.append((x,y))

bib = {}
for i,paar in enumerate(paarungen):
    for j,val in enumerate(paar):
        #dont@me
        if j==1:
            lol=0
        else:
            lol=1
        
        if val not in bib:
            bib[val] = []
        
        bib[val].append(paar[lol])

koord = {}        
#rand bauen
for val in bib:
    if len(bib[val]) == 2:
        koord[(0,0)] = val
        break

import math
seitenlänge = int(math.sqrt(len(bib)))
mitte = (int(seitenlänge/2),int(seitenlänge/2))

def jpgmodemrender(kord,koord,bib,seitenlänge):
    #print(f"kord: {kord} | koord: {koord}")
    (x,y) = kord
    if y == 0: # 1. zeile, nur links
        id_links=koord[(kord[0]-1, kord[1])]
        for valx in (bib[id_links]):  
            if valx in koord.values():
                continue       
            if x==seitenlänge-1:                
                if len(bib[valx]) == 2:
                    val=valx
            else:
                if len(bib[valx]) == 3:
                    val=valx
    elif x == 0: # 1. spalte, nur oben
        id_oben=koord[(kord[0], kord[1]-1)]
        for valx in (bib[id_oben]):     
            if valx in koord.values():
                continue      
            if y==seitenlänge-1:                
                if len(bib[valx]) == 2:
                    val=valx
            else:
                if len(bib[valx]) == 3:
                    val=valx
    else: # rest, oben und unten
        id_links=koord[(kord[0]-1, kord[1])]
        id_oben=koord[(kord[0], kord[1]-1)]
        for valx in bib[id_links]:
            if valx in koord.values():
                continue
            if valx in bib[id_oben]:
                val = valx
                break
      
    return val
        

for y in range(seitenlänge):
    for x in range(seitenlänge):
        kord=(x,y)
        if kord != (0,0):
            val = jpgmodemrender(kord,koord,bib,seitenlänge)
            koord[(kord)] = val
        if kord == mitte:
            print(f"Aufgabe 1: {val}")
        x+=1
    y+=1
#print(koord)

#Aufgabe2

for kord, val in koord.items():
    if val == 1:
        kord1 = kord
        break
s1 = (47,30)
s2 = (29,59)
s3 = (56,35)

translx = s1[0]-kord1[0]
transly = s1[1]-kord1[1]

koordt = {}
for kord in koord:
    xnew = kord[0] + translx
    ynew = kord[1] + transly
    koordt[(xnew,ynew)] = koord[kord]
    
def flip90(koord, s1):
    koordf = {}
    for kord in koord:
        diffx = s1[0]-kord[0]
        diffy = s1[1]-kord[1]
        xnew = s1[0] - diffy
        ynew = s1[1] + diffx
        koordf[(xnew,ynew)] = koord[kord]    
    return koordf

def mirrorx(koord,x1):
    koordm = {}
    for kord in koord:
        xnew = kord[0] - 2*(kord[0]-x1)
        ynew = kord[1]
        koordm[(xnew,ynew)] = koord[kord]    
    return koordm

def check(koord,s1,s2,s3):
    finish = True
    for kord, val in koord.items():
        if val == 1 and kord != s1:
            finish = False
            break
        if val == 2 and kord != s2:
            finish = False
            break
        if val == 3 and kord != s3:
            finish = False
            break        
    return finish
    
def jumparound(koord,s1,s2,s3):
    if check(koord,s1,s2,s3):
        return koord
    for i in range(4):
        koordm=mirrorx(koord,s1[0])
        if check(koordm,s1,s2,s3):
            return koordm
        koord=flip90(koord,s1)
        if check(koord,s1,s2,s3):
            return koord

koord = jumparound(koordt,s1,s2,s3)

for kord, val in koord.items():
    if val == 2026:
        print(kord)
        break