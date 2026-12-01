import lib

def p1():
    items = lib.read_lines()
    counts: dict[str, int] = {}
    for i in items:
        if i not in counts:
            counts[i] = 0
        counts[i] += 1
    ranked = sorted(counts.keys(), key=lambda k: counts[k], reverse=True)
    s = 1
    for i in ranked[:3]:
        s *= int(i)
    print(s)

def p2():
    items = lib.read_lines()
    counts: dict[str, int] = {}
    for i in items:
        if i not in counts:
            counts[i] = 0
        counts[i] += 1
    ranked = sorted(counts.keys(), key=lambda k: counts[k])
    s = 1
    for i in ranked[:3]:
        s *= int(i)
    print(s)

p2()
