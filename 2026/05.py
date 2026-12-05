from pathlib import Path
with open(Path(__file__).resolve().parent / "input" / "05.txt", "r") as file:
    line = file.readline()
    
def buttonpress(com,val):
    com = com[1:-1]
    valbackup = val
    
    if "*" in com:
        val *= int(com[1:])
    elif "/" in com:
        val = val // int(com[1:])
    elif "->" in com:
        val = int(str(val).replace(com[0:1], com[3:4]))
    elif "oct" in com:
        val = int(oct(val)[2:])
    elif "bksp" in com:
        if len(str(val)) <= 1:
            val = 0
        else:
            val = int(str(val)[:-1])
    else:
        if val == 0:
            val = int(com)
        else:
            val = int(str(val) + str(com))
            
    if len(str(val)) > 4:
        val = valbackup
    return val
    
commands = line.split()
results = [0]
for com in commands:
    val = 0
    val1 = buttonpress(com,val)
    if val1 not in results:
        results.append(val1)
    for com in commands:
        val2 = buttonpress(com,val1)
        if val2 not in results:
            results.append(val2)
        for com in commands:
            val3 = buttonpress(com,val2)
            if val3 not in results:
                results.append(val3)
                
result1 = 0
for result in results:
    result1 += result
print(result1)

# Aufgabe 2

results = [0]
i = 0
while i < len(results):
    for com in commands:
        val1 = buttonpress(com,results[i])
        if val1 not in results:
            results.append(val1)
    i+=1
    
result2 = 0
for result in results:
    result2 += result
print(result2)