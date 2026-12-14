"""Advent of code 2026
--- Day 6: Obscured Airfield ---
"""

import re
from collections import defaultdict
from copy import deepcopy
from itertools import combinations
from operator import add, sub

DIRECTIONS = (
    (1, 0),
    (0, 1),
    (-1, 0),
    (0, -1),
)

DIAGONALS = (
    (1, 1),
    (1, -1),
    (-1, 1),
    (-1, -1),
)


def file_to_list(filename: str):
    """Read text file to list of strings"""
    ENCODING = "utf-8"
    with open(filename, encoding=ENCODING) as f:
        lines = f.readlines()
    return [line.strip() for line in lines]


def parse_data(raw_data):
    """Parse the input"""
    G = defaultdict(dict)
    for line in raw_data:
        sr = re.search(r"(\d+)-(.*)", line)
        l = int(sr.group(1))
        ra = [int(x) for x in sr.group(2).split(",")]
        for r in ra:
            G[l][r] = None
            G[r][l] = None
    return G


def get_border_nodes(G):
    """node on the border have degree < 4"""
    border = set()
    for u, n in G.items():
        if len(n) < 4:
            border.add(u)
    return border


def get_centre_node(data):
    # strip away the borders to get the centre
    G = deepcopy(data)
    while len(G.keys()) > 1:
        border = get_border_nodes(G)
        for u in border:
            # remove edges to border node
            for v in G[u]:
                del G[v][u]
            # remove border node
            del G[u]
    return next(iter(G.keys()))


def solve_part_a(data) -> int:
    """Solve part A"""
    print(get_centre_node(data))


def get_opposite_node(G, n, m):
    """The opposite node to n over m
    For all neighbours pairs a,b of m
        if a,b have no other (than m) shared neighbours
        then a,b are opposites
            if a or b is n then return the other
    """
    for a in G[m]:
        if a == n:
            continue
        sn = set(G[a]) & set(G[n])
        if len(sn) == 1:
            return a
    return None


def fill_corners(G, grid, lvl):
    for v in DIAGONALS:
        d_pos = tuple([x * lvl for x in v])
        a_pos = tuple(map(add, d_pos, (-v[0], 0)))
        b_pos = tuple(map(add, d_pos, (0, -v[1])))
        c_pos = tuple(map(sub, d_pos, v))
        a = grid.get(a_pos)
        b = grid.get(b_pos)
        c = grid.get(c_pos)
        n = ((set(G[a]) & set(G[b])) - {c}).pop()
        grid[d_pos] = n


def fill_sides(G, grid, lvl):
    for x in range(-lvl + 1, lvl):
        n = grid[(x, lvl - 2)]
        m = grid[(x, lvl - 1)]
        c = get_opposite_node(G, n, m)
        grid[(x, lvl)] = c

        n = grid[(x, -lvl + 2)]
        m = grid[(x, -lvl + 1)]
        c = get_opposite_node(G, n, m)
        grid[(x, -lvl)] = c

        n = grid[(lvl - 2, x)]
        m = grid[(lvl - 1, x)]
        c = get_opposite_node(G, n, m)
        grid[(lvl, x)] = c

        n = grid[(-lvl + 2, x)]
        m = grid[(-lvl + 1, x)]
        c = get_opposite_node(G, n, m)
        grid[(-lvl, x)] = c


def dict_translate(g, t):
    ng = {}
    for p, v in g.items():
        q = tuple(map(add, p, t))
        ng[q] = v
    return ng


def dict_reflect_y(g):
    ng = {}
    for (r, c), v in g.items():
        r = -r
        q = (r, c)
        ng[q] = v
    return ng


def rotate90(v, about=(0, 0)):
    """Rotate anticlockwise 90"""
    return (-v[1], v[0])


def dict_rotate_90(g):
    ng = {}
    for p, v in g.items():
        q = rotate90(p)
        ng[q] = v
    return ng


def get_grid_limits(point_tuples):
    """Return the limits of the data"""
    if not point_tuples:
        return 0, 0, 0, 0
    min_x = min(point[0] for point in point_tuples)
    max_x = max(point[0] for point in point_tuples)
    min_y = min(point[1] for point in point_tuples)
    max_y = max(point[1] for point in point_tuples)
    return min_x, min_y, max_x, max_y


def dict_normalise(g):
    min_r, min_c, _, _ = get_grid_limits(g)
    sg = dict_translate(g, (-min_r, -min_c))
    return sg


def dict_dihedral_arrangements(g):
    """Generator for the 8 arrangements of a square grid
    returns a triple a,b,grid where a is the number of rotations and b reflections"""
    # Rotate 4 times
    # Reflect and rotate 4 times again
    sg = g
    # sz -= 1
    for a in range(4):
        yield sg
        sg = dict_rotate_90(sg)
        sg = dict_normalise(sg)

    sg = dict_reflect_y(sg)
    sg = dict_normalise(sg)
    for a in range(4):
        yield sg
        sg = dict_rotate_90(sg)
        sg = dict_normalise(sg)


def solve_part_b(G, fixed, target) -> int:

    # Probably a neater solution would be to use
    # shortest paths to find centre/corners and then triangulate
    # every grid coordinate to two corner distances

    # But here we are extending the sides then filling corners

    cn = get_centre_node(G)
    # set arbitrary top
    n0 = next(iter(G[cn].keys()))
    n2 = get_opposite_node(G, n0, cn)
    n13 = list(set(G[cn]) - {n0, n2})
    n1 = n13[0]
    n3 = n13[1]

    grid = {
        (0, 0): cn,
        (1, 0): n0,
        (0, 1): n1,
        (-1, 0): n2,
        (0, -1): n3,
    }

    fill_corners(G, grid, 1)

    lvl = 1
    while len(grid) < len(G):
        lvl += 1
        fill_sides(G, grid, lvl)
        fill_corners(G, grid, lvl)

    id_loc = {id: p for p, id in grid.items()}
    ids = {id_loc[x]: x for x in range(1, 4)}
    ids[id_loc[target]] = target

    fixed_df = {
        (i, j): tuple(map(sub, fixed[j], fixed[i])) for i, j in combinations(fixed, 2)
    }

    for arr in dict_dihedral_arrangements(ids):
        arr2 = {v: k for k, v in arr.items()}
        arr_df = {
            (i, j): tuple(map(sub, arr2[j], arr2[i])) for i, j in combinations(fixed, 2)
        }
        if arr_df == fixed_df:
            trg = arr2[target]
            adj = tuple(map(sub, fixed[1], arr2[1]))
            break

    ans = tuple(map(add, trg, adj))
    print(",".join(str(v) for v in ans))


fixed_ids = {
    1: (11, 20),
    2: (10, 22),
    3: (12, 20),
}


RAW_DATA = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""

DATA = parse_data(RAW_DATA.split())

solve_part_a(DATA)
solve_part_b(DATA, fixed_ids, 7)

# or with your data

# fixed_ids = {
#     1: (47, 30),
#     2: (29, 59),
#     3: (56, 35),
# }

# FILE_PATH = "/your/file/path"
# DATA = parse_data(file_to_list(FILE_PATH))
# solve_part_a(DATA)
# solve_part_b(DATA, fixed_ids, 2026)
