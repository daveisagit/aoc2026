"""Advent of code 2026
--- Day 5: Rhythmic Factory ---
"""

from sys import setrecursionlimit

setrecursionlimit(5000)


def file_to_string(filename: str):
    """Read whole file as string"""
    with open(filename, encoding="utf-8") as f:
        content = f.read()
    return content


def operate(v, op):
    """Return the new display value"""
    if op is None:
        return v
    if op[0] == "*":
        m = int(op[1:])
        return v * m
    if op[0] == "/":
        m = int(op[1:])
        return v // m
    if op[1:3] == "->":
        f = op[0]
        r = op[3]
        vs = str(v)
        vs = "".join([r if d == f else d for d in vs])
        return int(vs)
    if op == "oct":
        return int(oct(v)[2:])
    if op == "bksp":
        return v // 10

    # assume the only other option is a single digit
    m = int(op)
    return v * 10 + m


def parse_data(raw_data: str):
    """Parse the input"""
    btns = [btn[1:-1] for btn in raw_data.split(" ")]
    return btns


def solve_part_a(data) -> int:
    """Solve part A"""

    # recursively press buttons adding to the values set
    # terminate when we have pressed 3 buttons
    def nxt_btn(v, d):
        vals.add(v)
        if d > 2:
            return
        for btn in data:
            nv = operate(v, btn)
            nxt_btn(nv, d + 1)

    vals = set()
    nxt_btn(0, 0)
    print(sum(vals))


def solve_part_b(data) -> int:
    """Solve part B"""

    # recursively press buttons adding to the values set
    # terminate if value already known
    # only go to next level if 4 digits or less
    def nxt_btn(v):
        if v in vals:
            return
        vals.add(v)
        for btn in data:
            nv = operate(v, btn)
            if nv < 10000:
                nxt_btn(nv)

    vals = set()
    nxt_btn(0)
    print(sum(vals))


data = parse_data("[9] [*9] [/2] [1->9] [oct] [bksp]")

solve_part_a(data)
solve_part_b(data)

# or with your data
# FILE_PATH = "/your/file/path"
# DATA = parse_data(file_to_string(FILE_PATH))
# solve_part_a(DATA)
# solve_part_b(DATA)
