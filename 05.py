from lib import Color, Grid, Point, submit, display
import lib

class FancyMicrowave:
    def __init__(self):
        self.value: int = 0

    def clone(self):
        m = FancyMicrowave()
        m.value = self.value
        return m

    def reset(self):
        self.value = 0

    def try_set_value(self, value: int):
        if value < 10000:
            self.value = value

    def backspace(self):
        self.divide(10)

    def oct(self):
        self.try_set_value(int(oct(self.value)[2:]))

    def arrow(self, a: str, b: str):
        self.value = int(str(self.value).replace(a, b))

    def divide(self, a: int):
        self.value //= a

    def multiply(self, a: int):
        self.try_set_value(self.value * a)

    def append(self, a: str):
        self.try_set_value(int(str(self.value) + a))

    def push_button(self, button: str):
        if button == '[bksp]':
            self.backspace()
        elif button == '[oct]':
            self.oct()
        elif "->" in button:
            self.arrow(button[1], button[4])
        elif button[1] == "/":
            self.divide(int(button[2]))
        elif button[1] == "*":
            self.multiply(int(button[2]))
        else:
            self.append(button[1])

    def print(self):
        print(self.value)

def p1(inp: str):
    m = FancyMicrowave()
    buttons = inp.split()
    combs: list[list[str]] = [[]]
    for b1 in buttons:
        combs.append([b1])
        for b2 in buttons:
            combs.append([b1, b2])
            for b3 in buttons:
                combs.append([b1, b2, b3])
    seen: set[int] = set()
    for comb in combs:
        m.reset()
        for button in comb:
            m.push_button(button)
        # if m.value not in seen:
        #     print(f'{m.value}: {"".join(comb)}')
        seen.add(m.value)
    return sum(seen)

def search(seen: set[int], m: FancyMicrowave, buttons: list[str]):
    for button in buttons:
        clone = m.clone()
        clone.push_button(button)
        if clone.value in seen:
            continue
        seen.add(clone.value)
        search(seen, clone, buttons)

def p2(inp: str):
    seen: set[int] = set([0])
    search(seen, FancyMicrowave(), inp.split())
    return sum(seen)

import sys
sys.setrecursionlimit(999999999)
lib.submit(p1, p2)

