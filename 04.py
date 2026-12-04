from lib import Color, Grid, Point, submit, display
import lib

def test_instructions(instructions: list[str], barcode: str):
    ptr1 = 0
    ptr2 = 0
    while ptr2 < len(barcode):
        if instructions[ptr1] != barcode[ptr2]:
            return False
        ptr1 += 1
        ptr2 += 1
        if ptr1 >= len(instructions):
            ptr1 = 0
    return True

def compute_instructions(barcode: str):
    for inst_length in range(1, len(barcode)):
        display.clear()
        display.addstr(Point(0, display.size.y - 1), 'Current barcode:')
        display.addstr(Point(len('Current barcode:') + 1, display.size.y - 1), barcode)
        display.addstr(Point(0, display.size.y - 2), f'Checking instance length: {inst_length}')

        display.addstr(Point(0, display.size.y - 4), barcode)
        previous_pointer: int | None = None
        pointers: list[int] = []
        while True:
            if previous_pointer is None:
                next_pointer = 0
            else:
                next_pointer = previous_pointer + inst_length
            if next_pointer >= len(barcode):
                break

            pointers.append(next_pointer)
            previous_pointer = next_pointer

        success = True
        for offset in range(inst_length):
            display.clear_line(display.size.y - 5)
            required_ch: str | None = None
            for pointer in pointers:
                pointer = pointer + offset
                if pointer >= len(barcode):
                    continue

                display.addstr(Point(pointer, display.size.y - 5), '^')
                if barcode[pointer] == '?':
                    display.addstr(Point(pointer, display.size.y - 4), barcode[pointer], Color.GREEN)
                    continue

                if required_ch is None:
                    required_ch = barcode[pointer]
                    display.addstr(Point(pointer, display.size.y - 4), barcode[pointer], Color.GREEN)
                    continue

                if required_ch == barcode[pointer]:
                    display.addstr(Point(pointer, display.size.y - 4), barcode[pointer], Color.GREEN)
                    continue

                success = False
                display.addstr(Point(pointer, display.size.y - 4), barcode[pointer], Color.RED)
                if display.is_inert:
                    break

            if not success and display.is_inert:
                break
            display.flush()
            display.wait_seconds(0.1)

        if success:
            display.clear_line(display.size.y - 5)
            display.addstr(Point(0, display.size.y - 7), f'SUCCESS: {inst_length}')
            display.flush()
            display.wait_seconds(1)
            return inst_length
    return len(barcode)


def p1(inp: str):
    s = 0
    for barcode in inp.splitlines():
        if len(barcode) < 2:
            s += 1
            continue
        s += compute_instructions(barcode)
    return s

def p2(inp: str):
    inp = ''.join(inp.splitlines()).strip()
    return compute_instructions(inp)

# display.start()
lib.submit(p1, p2)
