from __future__ import annotations
import atexit
from collections.abc import Callable, Generator, Iterable
from enum import StrEnum
from functools import cache, cached_property
from typing import Any, override
import heapq
import math
import yaml
import curses
import time

class Case:
    def __init__(self, case_number: int, case_yaml: dict[str, Any]):
        self.case_number: int = case_number
        self.is_primary: bool = case_yaml.get('primary', False)
        self.input: str = case_yaml['input']
        self.answer_p1: str | None = None
        self.answer_p2: str | None = None
        if 'answers' in case_yaml:
            answers = case_yaml['answers']
            if 'p1' in answers:
                self.answer_p1 = str(answers['p1'])
            if 'p2' in answers:
                self.answer_p2 = str(answers['p2'])

    def submit(self, p1: Callable[[str], Any] | None = None, p2: Callable[[str], Any] | None = None):
        answer_p1: Any | None = None
        if p1 is not None:
            answer_p1 = p1(self.input)
        answer_p2: Any | None = None
        if p2 is not None:
            answer_p2 = p2(self.input)
        self.submit_answer(answer_p1, answer_p2)

    def submit_answer(self, answer_p1: Any | None = None, answer_p2: Any | None = None):
        if self.is_primary:
            print('Case', self.case_number, '(primary)')
        else:
            print('Case', self.case_number)
        p1_result: str | None = None
        p2_result: str | None = None

        if answer_p1 is not None:
            if self.answer_p1 is None:
                p1_result = f"  Part 1: [?] Submitted {answer_p1}"
            elif self.answer_p1 == str(answer_p1):
                p1_result = f"  Part 1: [✓] Expected {self.answer_p1}, submitted {answer_p1}"
            else:
                p1_result = f"  Part 1: [x] Expected {self.answer_p1}, submitted {answer_p1}"
        if p1_result is not None:
            print(p1_result)

        if answer_p2 is not None:
            if self.answer_p2 is None:
                p2_result = f"  Part 2: [?] Submitted {answer_p2}"
            elif self.answer_p2 == str(answer_p2):
                p2_result = f"  Part 2: [✓] Expected {self.answer_p2}, submitted {answer_p2}"
            else:
                p2_result = f"  Part 2: [x] Expected {self.answer_p2}, submitted {answer_p2}"
        if p2_result is not None:
            print(p2_result)

        print('')

def read_cases() -> list[Case]:
    '''
        expects a cases.yaml with the structure:

        - input: |-
            input text
            for the question
          # everything below is optional
          answers:
            p1: 1
            p2: 1
          primary: true
    '''
    with open('cases.yaml') as f:
        cases = yaml.safe_load(f)
        return [Case(i, c) for i, c in enumerate(cases)]

def submit(p1: Callable[[str], Any] | None = None, p2: Callable[[str], Any] | None = None):
    cases = read_cases()
    for case in cases:
        case.submit(p1, p2)

def read() -> str:
    '''
    read input.txt and format it as a newline-delimited list strings, stripping each line and omitting empty lines
    '''
    return '\n'.join(read_lines())

def read_lines() -> list[str]:
    '''
    read input.txt and format it as a list of strings,
    stripping each line and omitting empty lines
    '''
    lines = []
    with open('input.txt') as f:
        for line in f:
            line = line.strip()
            if len(line) > 0:
                lines.append(line.strip())
    return lines

def flatten[T](l: Iterable[Iterable[T]]) -> list[T]:
    return [i for j in l for i in j]

class Point:
    def __init__(self, x: int, y: int):
        self.x: int = x
        self.y: int = y
        self._hash: int = hash((self.x, self.y))

    @override
    def __str__(self):
        return f'({self.x}, {self.y})'
    @override
    def __repr__(self):
        return str(self)

    def __add__(self, other: Point) -> Point:
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Point) -> Point:
        return Point(self.x - other.x, self.y - other.y)

    def __neg__(self) -> Point:
        return Point(-self.x, -self.y)

    @override
    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Point):
            return False
        return other.x == self.x and other.y == self.y

    @override
    def __ne__(self, other: Any):
        return not self.__eq__(other)

    def integer_direction(self) -> Point:
        gcd = math.gcd(self.x, self.y)
        if gcd == 1:
            return self
        return Point(self.x // gcd, self.y // gcd)

    @override
    def __hash__(self) -> int:
        return self._hash

    def __mul__(self, scalar: int) -> Point:
        return Point(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar: int) -> Point:
        return self.__mul__(scalar)

    def __iter__(self):
        yield self.x
        yield self.y

class Grid[T]:
    def __init__(self, cells: list[list[T]]):
        self._width: int = len(cells[0])
        self._height: int = len(cells)
        self._cells: list[list[T]] = cells

    @property
    def width(self):
        return self._width

    @property
    def height(self):
        return self._height

    @classmethod
    def from_size(cls, width: int, height: int, default_value: Callable[[], T]):
        return cls([[default_value() for _x in range(width)] for _y in range(height)])

    @classmethod
    def from_string(cls, input: str, caster: Callable[[str], T] = lambda x: x):
        return cls([[caster(j) for j in i] for i in input.split('\n')])

    def clone(self):
        return Grid([[cell for cell in row] for row in self._cells])

    def convert[U](self, converter: Callable[[T], U]) -> Grid[U]:
        return Grid([[converter(cell) for cell in row] for row in self._cells])

    def invert_y(self):
        return Grid([[cell for cell in row] for row in self._cells][::-1])

    def cell(self, point: Point) -> None | T:
        if self.has_cell(point):
            return self._cells[self._height - 1 - point.y][point.x]
        return None

    def __getitem__(self, point: Point) -> T:
        cell = self.cell(point)
        if cell is None:
            raise KeyError(f"Point {point} not inside grid")
        return cell

    def __setitem__(self, point: Point, value: T):
        self._cells[self._height - 1 - point.y][point.x] = value

    def try_set(self, point: Point, value: T) -> bool:
        if self.has_cell(point):
            self[point] = value
            return True
        return False

    def enumerate(self) -> Generator[tuple[Point, T], None, None]:
        for y in range(self._height):
            for x in range(self._width):
                yield (Point(x, y), self._cells[self._height - 1 - y][x])

    def __iter__(self) -> Generator[Point]:
        for y in range(self._height):
            for x in range(self._width):
                yield Point(x, y)

    @override
    def __str__(self):
        rows = [''.join([str(cell) for cell in row]) for row in self._cells]
        return '\n'.join(rows)

    @override
    def __repr__(self):
        return str(self)

    def to_string(self, with_numbers: bool = False):
        if with_numbers:
            rows = [f'{self._height -x - 1:3} ' + '   '.join([f'{cell}' for cell in row]) for x, row in enumerate(self._cells)]
            s = '\n'.join(rows)
            s += '\n    ' + ''.join([f'{i:<4}' for i in range(self._width)])
            return s

        return self.__str__()

    def has_cell(self, point: Point) -> bool:
        return point.y >= 0 and point.y < self._height and point.x >= 0 and point.x < self._width

    def first(self, value: T) -> Point:
        for point, cell in self.enumerate():
            if cell == value:
                return point
        raise KeyError(f"Could not find cell with value {value}")

    def filter(self, filter: Callable[[T], bool]) -> list[Point]:
        return [p for p, c in self.enumerate() if filter(c)]



CARDINAL_DIRECTIONS = [
    Point(1, 0),
    Point(-1, 0),
    Point(0, 1),
    Point(0, -1)
]

ALL_DIRECTIONS = [
    Point(1, 0),
    Point(-1, 0),
    Point(0, 1),
    Point(0, -1),
    Point(1, 1),
    Point(-1, -1),
    Point(-1, 1),
    Point(1, -1)
]


class Heap[T]():
    def __init__(self, initial: list[T] | None = None):
        self._heap: list[T] = initial or []
        heapq.heapify(self._heap)  # pyright: ignore[reportArgumentType]

    def peek(self):
        if len(self._heap) == 0:
            return None
        return self._heap[0]

    def __len__(self):
        return len(self._heap)

    def pop(self) -> T:
        return heapq.heappop(self._heap)  # pyright: ignore[reportArgumentType]

    def push(self, value: T):
        return heapq.heappush(self._heap, value)  # pyright: ignore[reportArgumentType]

class DijkstraNode[T]:
    def __init__(self, value: T, distance: int | None = None):
        self.distance: int | None = distance
        self.closest_neighbours: dict[T, DijkstraNode[T]] = {}
        self.is_visited: bool = False
        self.value: T = value

    def __lt__(self, other: DijkstraNode[T]):
        assert self.distance != None
        assert other.distance != None
        return self.distance < other.distance

    @override
    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, DijkstraNode):
            return False
        return self.value == other.value

    @override
    def __hash__(self):
        return hash(self.value)

    @override
    def __repr__(self):
        return f'DijkstraNode({self.value}, {self.distance})'

class Dijkstra[T]:
    def __init__(self,
        start: T,
        end: T,
        get_neighbours: Callable[[T], list[tuple[T, int]]]):
        self._start: DijkstraNode[T] = DijkstraNode(start, 0)
        self._end: DijkstraNode[T] = DijkstraNode(end)
        self._get_neighbours: Callable[[T], list[tuple[T, int]]]  = get_neighbours

    def search(self, terminate_early: bool = False):
        todo_heap = Heap([self._start])
        todo_set: set[DijkstraNode[T]] = set([self._start])
        map: dict[T, DijkstraNode[T]] = { self._start.value: self._start }

        while len(todo_heap) != 0:
            current = todo_heap.pop()
            todo_set.remove(current)
            assert current.distance is not None

            if current == self._end:
                if terminate_early:
                    return map
                continue

            for neighbour_value, distance in self._get_neighbours(current.value):
                if neighbour_value not in map:
                    map[neighbour_value] = DijkstraNode(neighbour_value)
                neighbour = map[neighbour_value]

                if neighbour.is_visited:
                    continue

                new_distance = distance + current.distance
                if neighbour.distance is None or new_distance < neighbour.distance:
                    neighbour.distance = new_distance
                    neighbour.closest_neighbours = { current.value: current }

                    if neighbour not in todo_set:
                        todo_set.add(neighbour)
                        todo_heap.push(neighbour)

                elif neighbour.distance == new_distance:
                    neighbour.closest_neighbours[current.value] = current

            current.is_visited = True
        return map

class Color(StrEnum):
    GREEN = 'green'
    RED = 'red'

class Display:
    def __init__(self):
        self._started: bool = False
        self._paused: bool = False
        self._stdscr_ref: curses.window | None = None
        self._color_pairs: dict[Color, tuple[int,int]] = {
            Color.RED: (1, curses.COLOR_RED),
            Color.GREEN: (2, curses.COLOR_GREEN),
        }

    def __enter__(self):
        return self

    def __exit__(self):
        self.stop()

    @property
    def is_paused(self):
        return self._paused

    def pause(self):
        self._paused = True


    def resume(self):
        self._paused = False

    def _curses_color_pair(self, color: Color):
        return curses.color_pair(self._color_pairs[color][0])

    def start(self):
        if self._started:
            return

        self._started = True
        try:
            self._stdscr_ref = curses.initscr()
            curses.curs_set(False)
            curses.set_escdelay(25)
            curses.noecho()
            curses.cbreak()
            self._stdscr_ref.keypad(True)
            try:
                curses.start_color()
                curses.use_default_colors()
                for color, pair_data in self._color_pairs.items():
                    pair_number, curses_color = pair_data
                    curses.init_pair(pair_number, curses_color, -1)
            except:
                pass
        except:
            self.stop()
            raise

    def stop(self):
        self._paused = False
        if not self._started:
            return
        if self._stdscr_ref is not None:
            self._stdscr_ref.keypad(False)
            self._stdscr_ref = None
        curses.curs_set(True)
        curses.echo()
        curses.nocbreak()
        try:
            curses.endwin()
        except:
            pass

    @property
    def _win(self):
        assert self._stdscr_ref
        return self._stdscr_ref

    @property
    def _inert(self):
        return self._paused or not self._started

    @property
    def is_inert(self):
        return self._inert

    def clear(self):
        if self._inert:
            return
        self._win.clear()
    def clear_line(self, y: int):
        if self._inert:
            return
        self._win.move(self.size.y - y - 1, 0)
        self._win.clrtoeol()

    def addstr(self, point: Point, s: str, color: Color | None = None):
        if self._inert:
            return
        if color is None:
            self._win.addstr(self.size.y - point.y - 1, point.x, s)
        else:
            self._win.addstr(self.size.y - point.y - 1, point.x, s, self._curses_color_pair(color))

    def flush(self):
        if self._inert:
            return
        self._win.refresh()

    def wait_for_enter(self):
        if self._inert:
            return
        while self._win.getch() not in (curses.KEY_ENTER, 10, 13):
            pass

    def wait_seconds(self, seconds: float):
        if self._inert:
            return
        time.sleep(seconds)

    @cached_property
    def size(self) -> Point:
        if self._inert:
            return Point(0, 0)
        y, x = self._win.getmaxyx()
        return Point(x, y)

display = Display()
def _cleanup():
    display.stop()
atexit.register(_cleanup)
