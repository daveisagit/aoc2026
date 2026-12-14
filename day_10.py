"""Advent of code 2026
--- Day 10: Icy Expanse ---
"""

from collections import defaultdict, deque
from heapq import heappop, heappush
from itertools import count
from math import inf, prod
from operator import add

directions = {
    ">": (0, 1),
    "^": (-1, 0),
    "<": (0, -1),
    "v": (1, 0),
}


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


def parse_data(raw_data):
    """Parse the input"""
    grids = []
    secs = input_sections(raw_data)
    for sec in secs:
        grid = grid_lists_to_dict(sec, ".S@")
        grids.append(grid)
    return grids


def maze_to_graph(start, maze, directed=False, path_char=".", node_chars=""):
    """Take a maze expressed as a dict of path points the value
    being either a normal path or a specific direction (<>^v)
    and return a directed graph of it.
    If directed is false then all edges modelled as 2 directed edges.
    Force nodes via node_chars
    """
    gph = defaultdict(dict)
    bfs = deque()
    seen = set()

    # state is from_node, edge_cost, prv, cur
    state = None, 0, None, start

    bfs.append(state)
    while bfs:
        state = bfs.popleft()
        from_node, edge_cost, prv, cur = state

        # what are the choices
        deg = 0
        choices = set()
        for d, dv in directions.items():
            nxt = tuple(map(add, cur, dv))
            if nxt not in maze:
                continue
            deg += 1
            inc = False
            if directed and maze[nxt] == d:
                inc = True
            if maze[nxt] in path_char or maze[nxt] in node_chars:
                inc = True
            if inc:
                choices.add(nxt)

        if deg == 2 and maze[cur] not in node_chars and cur != start:
            # if choices = 2 we are on an edge
            # we don't want to turn around
            choices.discard(prv)
        else:
            # otherwise we are on a node
            # record the best completed edge
            if from_node:
                if from_node in gph and cur in gph[from_node]:
                    edge_cost = min(edge_cost, gph[from_node][cur])
                gph[from_node][cur] = edge_cost

            # if we've already been here
            if cur in seen:
                continue

            # this is new from_node
            from_node = cur
            edge_cost = 0
            seen.add(cur)

        # put the choices on the queue
        for nxt in choices:
            new_state = from_node, edge_cost + 1, cur, nxt
            bfs.append(new_state)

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
            row += " "
        print(row)


def file_to_list(filename: str):
    """Read text file to list of strings"""
    ENCODING = "utf-8"
    with open(filename, encoding=ENCODING) as f:
        lines = f.readlines()
    return [line.strip() for line in lines]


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
    all_totals = []
    for g in data:
        robots = [k for k, v in g.items() if v == "@"]
        shelters = [k for k, v in g.items() if v == "S"]
        total_distances = 0
        for r in robots:
            m = maze_to_graph(r, g, node_chars="@S")
            am = get_adjacency_matrix(m)
            for s in shelters:
                if s in am[r]:
                    distance = am[r][s]
                    break
            total_distances += distance
        all_totals.append(total_distances)
    print(prod(all_totals))


def solve_part_b(data) -> int:
    """Solve part B"""
    # using A*
    # priority is f = g + h, where
    # g is the number of steps
    # h is the furthest distance of a robot from its shelter (the heuristic)

    total_ans = 1
    for g in data:
        robots = [k for k, v in g.items() if v == "@"]
        shelters = [k for k, v in g.items() if v == "S"]

        robo_data = []

        for r in robots:
            m = maze_to_graph(r, g, node_chars=".@S")
            am = get_adjacency_matrix(m, include_diagonal=True)
            rd = {"@": r, "G": m, "A": am}
            for s in shelters:
                if s in am:
                    rd["S"] = s
                    break
            robo_data.append(rd)

        heap = []

        start = tuple(robots)
        seen = {start: 0}
        g = 0
        h = max([r["A"][r["@"]][r["S"]] for r in robo_data])
        f = g + h
        state = f, g, start
        heappush(heap, state)

        while heap:
            state = heappop(heap)
            f, g, r_pos = state

            # once f=g it means h=0
            # => all robots are in their shelters
            if f == g:
                total_ans *= g
                break

            # if we've taken more steps to get an already
            # known state then ignore this branch
            if r_pos in seen and g > seen[r_pos]:
                continue

            # try all the directions
            for d in directions.values():
                n_pos = tuple(
                    tuple(map(add, p, d)) if tuple(map(add, p, d)) in rd["A"] else p
                    for p, rd in zip(r_pos, robo_data)
                )

                # if the new state has already been seen and
                # this time round is not an improvement then don't explore
                if n_pos in seen and seen[n_pos] <= g + 1:
                    continue

                # add the new state to what has been seen
                seen[n_pos] = g + 1

                # our heuristic is the distance of the furthest robot
                h = max([rd["A"][p][rd["S"]] for p, rd in zip(n_pos, robo_data)])

                # g is our instruction length (i.e. steps)
                # we optimise with f=g+h
                n_state = g + 1 + h, g + 1, n_pos
                heappush(heap, n_state)

    print(total_ans)


RAW_DATA = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""

DATA = parse_data(RAW_DATA.split("\n"))
solve_part_a(DATA)
print(21 * 16 * 34)
solve_part_b(DATA)

# with your data
# FILE_PATH = "/your/file/path"
# RAW_DATA = file_to_list(FILE_PATH)
# DATA = parse_data(RAW_DATA)
# solve_part_a(DATA)
# solve_part_b(DATA)
