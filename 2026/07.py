from pathlib import Path
with open(Path(__file__).resolve().parent / "input" / "07.txt", "r") as file:
    lines = file.readlines()
    
def isat(koord,kord,name):
    koord[kord] = name
    return koord
    
def isfrom(koord,weg,kord,name):
    x = kord[0] + weg[0]
    y = kord[1] + weg[1]
    koord[(x,y)] = name
    return koord

def isbetween(koord,akord,bkord,name):            
    x = (akord[0]+bkord[0])/2
    y = (akord[1]+bkord[1])/2
    koord[(x,y)] = name
    
    return koord

koord = {}
längepre = len(lines) + 1
while längepre != len(lines):
    längepre = len(lines)
    for lineo in lines.copy():
        line=lineo.strip()
        if " is at " in line:
            name,kordstr = line.split(" is at ")
            x,y = kordstr.split(",")
            kord = (int(x), int(y))
            koord = isat(koord,kord,name)
            lines.remove(lineo)        
            
        elif "from" in line:
            name,rest = line.split(" is ")
            wegstr,anker = rest.split(" from ")
            x,y = wegstr.split(",")
            weg = (int(x), int(y))
            
            for kord, val in koord.items():
                if val == anker:
                    koord = isfrom(koord,weg,kord,name)
                    lines.remove(lineo)
                    break
        
        elif "is between" in line:
            name,rest = line.split(" is between ")
            a,b = rest.split(" and ")
            
            afound = False
            bfound = False
            for kord, val in koord.items():
                if val == a:
                    akord=kord
                    afound=True
                if val == b:
                    bkord=kord
                    bfound=True
                if afound and bfound:
                    koord = isbetween(koord,akord,bkord,name)
                    lines.remove(lineo)   
                    break
        
        
        
for kord, val in koord.items():
    if val == "SHOVEL":
        print(kord)
        break
    
    