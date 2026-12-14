"""Advent of code 2026
--- Day 3: Foggy Forest ---
"""


def file_to_list(filename: str):
    """Read text file to list of strings"""
    ENCODING = "utf-8"
    with open(filename, encoding=ENCODING) as f:
        lines = f.readlines()
    return [line.strip() for line in lines]


def parse_data(raw_data):
    """Parse the input"""
    grid = set()
    sz = 0
    for ri, row in enumerate(raw_data):
        for ci, content in enumerate(row):
            if content != "#":
                continue
            p = (ri, ci)
            grid.add(p)
            sz = max(sz, ri)
            sz = max(sz, ci)
    return sz, grid


def solve_part_a(data) -> int:
    """Solve part A"""
    sz, grid = data
    cnt = 0
    for p in grid:
        r, c = p
        # check each possible square with p being the top left corner
        for s in range(1, sz + 1 - max(p)):
            if (r, c + s) in grid and (r + s, c + s) in grid and (r + s, c) in grid:
                cnt += 1
    print(cnt)


def solve_part_b(data) -> int:
    """Solve part B"""
    sz, grid = data
    cnt = 0
    for p in grid:
        r, c = p
        # for every possible vector (sr,sc) being +ve
        # starting sr from 0 & sc from 1 means we should not double count
        # squares orthogonal to the grid
        for sr in range(sz + 1 - r):
            for sc in range(1, sz + 1 - c):
                c1 = (r + sr, c + sc)
                c2 = (r + sr + sc, c + sc - sr)
                c3 = (r + sc, c - sr)

                if c1 in grid and c2 in grid and c3 in grid:
                    cnt += 1
    print(cnt)


RAW_DATA = """#.#.#
.....
#.#.#
.....
#.#.#"""

DATA = parse_data(RAW_DATA.split())
solve_part_a(DATA)

RAW_DATA = """#####
#####
#####
#####
#####"""

DATA = parse_data(RAW_DATA.split())
solve_part_a(DATA)

RAW_DATA = """#.###
.##.#
##.##
.#.#.
.##.#"""

DATA = parse_data(RAW_DATA.split())
solve_part_b(DATA)


RAW_DATA = """########
#######
#######
#######
#######
#######
#######"""

DATA = parse_data(RAW_DATA.split())
solve_part_b(DATA)


# or with your data
# FILE_PATH = "/your/file/path"
# RAW_DATA = file_to_list(FILE_PATH)
# DATA = parse_data(RAW_DATA)
# solve_part_a(DATA)
# solve_part_b(DATA)
