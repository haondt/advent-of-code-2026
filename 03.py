from lib import Grid, Point
import lib

def find_right_corners(grid: Grid[str], top_left: Point) -> list[Point]:
    for x in range(top_left.x, grid.width):
        print(x)
    return []

def p1(inp: str):
    grid: Grid[str] = Grid.from_string(inp)

    trees_by_row: dict[int, set[int]] = {}
    trees: set[Point] = set()
    for p, v in grid.enumerate():
        if v != "#":
            continue
        if p.y not in trees_by_row:
            trees_by_row[p.y] = set()
        trees_by_row[p.y].add(p.x)
        trees.add(p)

    # print(grid.to_string(True))

    s = 0
    for y in trees_by_row:
        for x in trees_by_row[y]:
            for top_right_corner_x in trees_by_row[y]:
                if top_right_corner_x <= x:
                    continue
                edge_length = top_right_corner_x - x
                bottom_right_corner = Point(top_right_corner_x, y - edge_length)
                bottom_left_corner = Point(x, bottom_right_corner.y)

                if grid.cell(bottom_right_corner) == "#" and grid.cell(bottom_left_corner) == "#":
                    s += 1
    return s

def p2(inp: str):
    grid: Grid[str] = Grid.from_string(inp)
    # print(grid.to_string(True))

    top_left_corners: set[Point] = set(grid.filter(lambda c: c == "#"))
    s = 0
    for tl in top_left_corners:
        for tr in top_left_corners:
            dx = tr.x - tl.x
            dy = tr.y - tl.y

            if dx <= 0 or dy > 0:
                continue

            br = Point(tr.x + dy, tr.y - dx)
            if br not in top_left_corners:
                continue

            bl = Point(br.x - dx, br.y - dy)
            if bl not in top_left_corners:
                continue
            s += 1
    return s

lib.submit(p1, p2)
# lib.submit(p2=p2)
# lib.read_cases()[0].submit(p2=p2)
