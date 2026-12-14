"""Advent of code 2026
--- Day 9: Peaceful Parlor ---
"""

from collections import defaultdict
from operator import add, sub
from sys import setrecursionlimit

setrecursionlimit(10000)

symbols = {
    "L": "UR",
    "J": "UL",
    "7": "DL",
    "F": "DR",
    "|": "UD",
    "-": "LR",
    "#": None,
}

costs = {
    "L": 11,
    "J": 13,
    "7": 7,
    "F": 5,
    "|": 2,
    "-": 3,
}

directions = {
    ">": (0, 1),
    "^": (-1, 0),
    "<": (0, -1),
    "v": (1, 0),
}

directions_UDLR = {
    "R": (0, 1),
    "U": (-1, 0),
    "L": (0, -1),
    "D": (1, 0),
}

v2d = {v: d for d, v in directions_UDLR.items()}
d2c = {d: c for c, d in symbols.items() if d}


def dump_grid(grid):
    """See the start at time = t"""
    min_r, min_c, max_r, max_c = get_grid_limits(grid)
    for r in range(min_r, max_r + 1):
        row = ""
        for c in range(min_c, max_c + 1):
            p = (r, c)
            if p in grid:
                row += grid[p]
                continue
            row += "."
        print(row)


def get_grid_limits(point_tuples):
    """Return the limits of the data"""
    if not point_tuples:
        return 0, 0, 0, 0
    min_x = min(point[0] for point in point_tuples)
    max_x = max(point[0] for point in point_tuples)
    min_y = min(point[1] for point in point_tuples)
    max_y = max(point[1] for point in point_tuples)
    return min_x, min_y, max_x, max_y


def grid_lists_to_dict(grid, content_filter=None):
    """Given list of list, return dict of coord tuple"""
    new_grid = {}
    for ri, row in enumerate(grid):
        for ci, content in enumerate(row):
            if content_filter and content not in content_filter:
                continue
            p = (ri, ci)
            new_grid[p] = content
    return new_grid


def file_to_list(filename: str):
    """Read text file to list of strings"""
    ENCODING = "utf-8"
    with open(filename, encoding=ENCODING) as f:
        lines = f.readlines()
    return [line.strip() for line in lines]


def parse_data(raw_data):
    """Parse the input"""
    cells = grid_lists_to_dict(raw_data)
    return cells


def make_graph(grid, R, C):
    G = defaultdict(dict)
    for r in range(R + 1):
        for c in range(C + 1):
            p = (r, c)
            if grid.get(p) == "#":
                continue
            if grid.get(p) in symbols:
                for dc in symbols[grid.get(p)]:
                    d = directions_UDLR[dc]
                    np = tuple(map(add, p, d))
                    G[p][np] = 1
                    G[np][p] = 1
                continue

            for d in directions.values():
                np = tuple(map(add, p, d))
                if grid.get(np) == ".":
                    G[p][np] = 1
                    G[np][p] = 1
    return G


def resolve_known_paths(data) -> int:
    """Return the graph and grid for part A"""
    _, _, max_r, max_c = get_grid_limits(data)
    G = make_graph(data, max_r, max_c)

    # take a copy
    grid = {k: v for k, v in data.items()}

    stop = False
    while not stop:
        stop = True
        check = {p for p, ch in grid.items() if ch == "."}
        for p in check:
            if len(G[p]) == 2:
                # if just 2 neighbours then we know the symbol
                ds = ""
                for n in G[p]:
                    dv = tuple(map(sub, n, p))
                    d = v2d[dv]
                    ds += d
                if ds not in symbols.values():
                    ds = ds[::-1]
                ch = d2c[ds]
                grid[p] = ch
                stop = False

            if len(G[p]) == 3:
                # if 2 neighbours are known then
                # the unknown one will not be connected
                opts = [n for n in G[p] if grid[n] == "."]
                if len(opts) == 1:
                    n = opts[0]
                    if p in G and n in G[p]:
                        del G[p][n]
                    if n in G and p in G[n]:
                        del G[n][p]
                    stop = False

            if len(G[p]) == 4:
                # if 2 neighbours are known then
                # the unknown other 2 will not be connected
                opts = [n for n in G[p] if grid[n] == "."]
                if len(opts) == 2:
                    for n in opts:
                        if p in G and n in G[p]:
                            del G[p][n]
                        if n in G and p in G[n]:
                            del G[n][p]
                    stop = False

    return G, grid


def get_total_cost(grid):
    """Return the total cost"""
    total = 0
    for p, ch in grid.items():
        if ch not in costs:
            continue
        cost = costs[ch]
        pf = p[1] * 1000 + p[0] + 1
        total += pf * cost
    return total


def solve_part_a(data) -> int:
    _, grid = resolve_known_paths(data)
    print(get_total_cost(grid))


CHAR_MAP = {
    ((1, 0), (1, 0)): "|",
    ((1, 0), (0, 1)): "L",
    ((1, 0), (0, -1)): "J",
    ((-1, 0), (-1, 0)): "|",
    ((-1, 0), (0, 1)): "F",
    ((-1, 0), (0, -1)): "7",
    ((0, 1), (0, 1)): "-",
    ((0, 1), (1, 0)): "7",
    ((0, 1), (-1, 0)): "J",
    ((0, -1), (0, -1)): "-",
    ((0, -1), (1, 0)): "F",
    ((0, -1), (-1, 0)): "L",
}

OUT_VECTORS = {(v, k[0]): k[1] for k, v in CHAR_MAP.items()}

FLAT_MAP = [(k[0], k[1], ch) for k, ch in CHAR_MAP.items()]


def valid_symbol(grid, p, sym, check_for_loop):
    """Return True if ok to place this symbol here"""

    #
    # can we place this symbol here based on the known neighbours
    #

    # the ways to exit this symbol
    out_vectors = {vo for _, vo, ch in FLAT_MAP if ch == sym}

    # each direction must be considered as valid
    for d in directions.values():
        n = tuple(map(add, p, d))

        if n not in grid or grid[n] == "#":
            if d in out_vectors:
                # the symbol would send us out of the grid
                return False
            else:
                # nothing more to consider
                continue

        n_sym = grid[n]

        # if the neighbour is not yet known then nothing to check against
        if n_sym == ".":
            continue

        # check the neighbouring symbol has a matching edge
        # return false if they do match
        n_in_vectors = {vi for vi, _, ch in FLAT_MAP if ch == n_sym}
        if (
            d in out_vectors
            and d not in n_in_vectors
            or d not in out_vectors
            and d in n_in_vectors
        ):
            return False

    #
    # check for local loop closure, but not for the last one
    # which we expect to be a loop
    #

    if not check_for_loop:
        return True

    # get an arbitrary starting direction
    # follow your nose until a . or back to
    # where we started.
    d = next(vo for _, vo, ch in FLAT_MAP if ch == sym)
    cp = p
    while True:
        cp = tuple(map(add, cp, d))
        if cp == p:
            return False
        ch = grid[cp]
        if ch == ".":
            return True
        d = OUT_VECTORS[(ch, d)]


def solve_part_b(data) -> int:
    """Solve part B"""

    # DFS via recursion with backtracking on the grid

    _, grid = resolve_known_paths(data)
    to_resolve = [p for p, ch in grid.items() if ch == "."]

    def resolve(idx):
        # if no more to resolve, then return True up the stack
        if idx == len(to_resolve):
            return True

        # the grid position we are trying to resolve
        p = to_resolve[idx]

        for sym in costs:
            # check for a closed loop except for the last one
            if not valid_symbol(grid, p, sym, idx < (len(to_resolve) - 1)):
                continue
            grid[p] = sym

            if resolve(idx + 1):
                return True

            # put it back if recursion returns false
            grid[p] = "."

        # we could not find a valid symbol
        return False

    resolve(0)
    print(get_total_cost(grid))


RAW_DATA = """F-7
|#|
L-J"""
DATA = parse_data(RAW_DATA.split())
solve_part_a(DATA)


RAW_DATA = """...#..
......
F...F.
L..7..
......
...#.."""
DATA = parse_data(RAW_DATA.split())
solve_part_a(DATA)

RAW_DATA = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""
DATA = parse_data(RAW_DATA.split())
solve_part_a(DATA)


# with your data
# FILE_PATH = "/your/file/path"
# RAW_DATA = file_to_list(FILE_PATH)
# DATA = parse_data(RAW_DATA)
# solve_part_a(DATA)
# solve_part_b(DATA)
