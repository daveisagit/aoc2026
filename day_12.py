"""Advent of code 2026
--- Day 12: Unfathomable Workshop ---
"""

from collections import defaultdict
from functools import cache
from heapq import heappop, heappush
from itertools import count
from math import inf
from operator import add

directions = {
    ">": (0, 1),
    "^": (-1, 0),
    "<": (0, -1),
    "v": (1, 0),
}


def file_to_list(filename: str):
    """Read text file to list of strings"""
    ENCODING = "utf-8"
    with open(filename, encoding=ENCODING) as f:
        lines = f.readlines()
    return [line.strip() for line in lines]


def input_sections(raw_data, delimiter=None):
    """For when input is in sections"""
    sections = []
    section = []
    for line in raw_data:
        if (
            delimiter is None
            and line == ""
            or delimiter is not None
            and delimiter in line
        ):
            if section:
                sections.append(section)
            section = []
            continue
        section.append(line)
    if section:
        sections.append(section)
    return sections


def split_into_groups(a_list: list, size: int):
    """Split a list into groups of a fixed size"""
    for idx in range(0, len(a_list), size):
        yield a_list[idx : idx + size]


def parse_data(raw_data):
    """Parse the input"""
    # each rooms has
    # - a recursive plan
    # - a graph for the mundane plan
    # - the nodes which are doorways in the mundane plan
    # - an adjacency matrix of doorways in the mundane plan
    rooms = {}
    for rm, rec, plan in split_into_groups(input_sections(raw_data), 3):
        id = rm[0][6]
        g = grid_lists_to_dict(plan)
        min_r, min_c, max_r, max_c = get_grid_limits(g)
        G = make_graph_from_grid(g)
        doorways = {
            n
            for n in G
            if n[0] == min_r or n[0] == max_r or n[1] == min_c or n[1] == max_c
        }
        am = get_adjacency_matrix(G, doorways)
        rooms[id] = (rec, G, doorways, am)
    return max_r + 1, rooms


def make_graph_from_grid(grid, path_char="."):
    """Return a graph with a node for every step in the path"""
    gph = defaultdict(dict)
    for p, ch in grid.items():
        if ch not in path_char:
            continue
        for d in directions.values():
            np = tuple(map(add, p, d))
            if np in grid and grid[np] in path_char:
                gph[p][np] = 1
                gph[np][p] = 1
    return gph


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


def get_grid_limits(point_tuples):
    """Return the limits of the data"""
    if not point_tuples:
        return 0, 0, 0, 0
    min_x = min(point[0] for point in point_tuples)
    max_x = max(point[0] for point in point_tuples)
    min_y = min(point[1] for point in point_tuples)
    max_y = max(point[1] for point in point_tuples)
    return min_x, min_y, max_x, max_y


def all_nodes(gph):
    """Return all the nodes of a graph as a set"""
    nodes = set()
    for u, v in gph.items():
        nodes.add(u)
        nodes.update(v.keys())
    return nodes


def dijkstra_paths(gph, source, target=None, weight_attr=None):
    """Uses Dijkstra's algorithm to find shortest path from source -> target
    If no specific target given then return them all"""
    push = heappush
    pop = heappop
    dist = {}  # dictionary of final distances
    seen = {}
    paths = {source: [source]}
    # fringe is heapq with 3-tuples (distance,c,node)
    # use the count c to avoid comparing nodes (may not be able to)
    c = count()
    fringe = []
    seen[source] = 0
    push(fringe, (0, next(c), source))
    while fringe:
        (d, _, v) = pop(fringe)
        if v in dist:
            continue  # already searched this node.
        dist[v] = d
        if v == target:
            break
        for u, attrs in gph[v].items():
            cost = attrs
            if weight_attr:
                cost = attrs[weight_attr]
            vu_dist = dist[v] + cost

            if u not in seen or vu_dist < seen[u]:
                seen[u] = vu_dist
                push(fringe, (vu_dist, next(c), u))
                paths[u] = paths[v] + [u]

    if target:
        return dist[target], paths[target]
    return dist, paths


def get_adjacency_matrix(
    gph, nodes=None, weight_attr=None, include_unreachable=False, include_diagonal=False
):
    """Returns the adjacency matrix (as dict)"""
    matrix = {}
    if nodes is None:
        nodes = all_nodes(gph)

    if include_unreachable:
        for u in nodes:
            matrix[u] = {}
            for v in nodes:
                matrix[u][v] = inf
                if u == v and include_diagonal:
                    matrix[u][v] = 0

    for u in nodes:
        distances, _ = dijkstra_paths(gph, u, weight_attr=weight_attr)
        if not include_unreachable:
            matrix[u] = {}
        for v, d in distances.items():
            if u == v:
                if include_diagonal:
                    matrix[u][v] = 0
                continue
            if v not in nodes:
                continue
            matrix[u][v] = d
    return matrix


def solve_part_a(data) -> int:
    """Solve part A"""

    @cache
    def get_am_at_level(rm, TL):
        """Returns an adjacency matrix of the shortest routes between external doorways
        for a given room and recursion level"""
        if TL == 0:
            return rooms[rm][3]

        # build a new graph for this room and level
        # using the recursive plan
        rec_plan = rooms[rm][0]
        sz = base_sz**TL
        G = defaultdict(dict)
        for r in range(base_sz):
            for c in range(base_sz):
                offset = (r * sz, c * sz)
                nr = rec_plan[r][c]
                am = get_am_at_level(nr, TL - 1)
                for u, n in am.items():
                    u = tuple(map(add, u, offset))
                    for v, d in n.items():
                        v = tuple(map(add, v, offset))
                        G[u][v] = d

        # connect the internal doorways
        for u in G:
            for d in directions.values():
                n = tuple(map(add, u, d))
                if n in G and n not in G[u]:
                    G[u][n] = 1

        # create a new adjacency matrix for the external doorways
        new_limit = base_sz ** (TL + 1) - 1
        ext_doorways = {
            n
            for n in G
            if n[0] == 0 or n[0] == new_limit or n[1] == 0 or n[1] == new_limit
        }
        am = get_adjacency_matrix(G, ext_doorways)

        return am

    DEPTH = 9
    base_sz, rooms = data
    am = get_am_at_level("T", DEPTH)

    # find the shortest path between the left and right edges
    limit = base_sz ** (DEPTH + 1) - 1
    best = inf
    for u, n in am.items():
        if u[1] != 0:
            continue
        sd = min([d for v, d in n.items() if v[1] == limit], default=inf)
        best = min(best, sd)
    print(best)


RAW_DATA = """Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##"""

DATA = parse_data(RAW_DATA.split("\n"))
solve_part_a(DATA)


# with your data
# FILE_PATH = "/your/file/path"
# RAW_DATA = file_to_list(FILE_PATH)
# DATA = parse_data(RAW_DATA)
# solve_part_a(DATA)
