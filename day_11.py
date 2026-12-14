"""Advent of code 2026
--- Day 11: Sprawling Warehouse ---
"""


def tok(in_str: str, delim=" ") -> list:
    """Tokenize i.e. split and strip"""
    return [e.strip() for e in in_str.split(delim)]


def file_to_list(filename: str):
    """Read text file to list of strings"""
    ENCODING = "utf-8"
    with open(filename, encoding=ENCODING) as f:
        lines = f.readlines()
    return [line.strip() for line in lines]


def parse_data(raw_data):
    """Parse the input"""
    data = []
    for line in raw_data:
        cond = None
        expr = line
        if "if" in line:
            arr = tok(line, "if")
            expr = arr[0]
            cond = arr[1]
            arr = tok(cond)
            cond = (arr[1], int(arr[2]))
        expr = expr[6:]
        expr = tuple(tok(expr))
        data.append((cond, expr))

    return data


def get_output(data, inp):
    acc = inp
    for cond, expr in data:
        if cond and (
            cond[0] == "<" and acc >= cond[1] or cond[0] == ">" and acc <= cond[1]
        ):
            continue
        if expr[0] == "acc":
            v = int(expr[2])
            if expr[1] == "+":
                acc += v
            else:
                acc -= v
        else:
            v = int(expr[0])
            if expr[1] == "+":
                acc = v + acc
            else:
                acc = v - acc

    return acc


def solve_part_a(data) -> int:
    """Solve part A"""
    print(get_output(data, 2026))


def cond_true(cond, v):
    return cond[0] == "<" and v < cond[1] or cond[0] == ">" and v > cond[1]


def get_inv_res(expr, acc):
    if expr[0] == "acc":
        v = int(expr[2])
        if expr[1] == "+":
            return acc - v
        else:
            return acc + v

    else:
        v = int(expr[0])
        if expr[1] == "+":
            return acc - v
        else:
            return v - acc


def solve_part_b_ex(data) -> int:
    """Solve part B - only for a small example"""

    # test the inverse function, ignoring conditions
    rmv_if = [(None, e) for _, e in data]
    o = get_output(rmv_if, 2026)
    assert o != 2026
    for _, expr in rmv_if[::-1]:
        o = get_inv_res(expr, o)
    assert o == 2026

    res = {2026}
    for cond, expr in data[::-1]:
        if cond is None:
            res = {get_inv_res(expr, x) for x in res}
            continue
        prv = {get_inv_res(expr, x) for x in res}

        keep = {x for x in res if not cond_true(cond, x)}
        extra = {x for x in prv if cond_true(cond, x)}

        res = keep | extra

    return len(res)


def get_outside_cond(cond, rng):
    """Return the range outside the condition"""
    a, b = rng
    x = cond[1]
    if cond[0] == "<":
        # x  a----b
        #    a----b
        if x < a:
            return a, b

        # a----x----b
        #      x----b
        if a <= x <= b:
            return x, b
        return None
    else:
        # a----b  x
        # a----b
        if b <= x:
            return a, b

        # a----x----b
        # a----x
        if a <= x <= b:
            return a, x
        return None


def get_inside_cond(cond, rng):
    """Return the range inside the condition"""
    a, b = rng
    x = cond[1]
    if cond[0] == "<":
        # a----b  x
        # a----b
        if b < x:
            return a, b

        # a----x----b
        # a----x
        if a < x <= b:
            return a, x - 1
        return None
    else:
        # x  a----b
        #    a----b
        if x < a:
            return a, b

        # a----x----b
        #      x----b
        if a <= x < b:
            return x + 1, b
        return None


def get_inv_rng(expr, rng):
    """Find the range output from the inverted expression"""
    a, b = rng
    a2 = get_inv_res(expr, a)
    b2 = get_inv_res(expr, b)
    if a2 < b2:
        return (a2, b2)
    return (b2, a2)


def solve_part_b(data) -> int:
    """Solve part B"""

    # need to handle ranges as opposed to single integers
    # it might be easier using both inclusive for the split
    # which occurs in the inverted expression.

    # but easier using inc,exc for the merge
    # mmm .......

    res = {(2026, 2026)}
    for cond, expr in data[::-1]:
        if cond is None:
            res = {get_inv_rng(expr, x) for x in res}
            continue
        prv = {get_inv_rng(expr, x) for x in res}

        keep = {get_outside_cond(cond, x) for x in res if get_outside_cond(cond, x)}
        extra = {get_inside_cond(cond, x) for x in prv if get_inside_cond(cond, x)}

        res = keep | extra

        # janky merge of the ranges
        cont = True
        while cont:
            cont = False
            rng_x = next(iter(res))
            a, b = rng_x
            for rng_y in res:
                if rng_y == rng_x:
                    continue
                c, d = rng_y
                if (
                    a <= c <= b + 1
                    or a - 1 <= d <= b
                    or c <= a <= d + 1
                    or c - 1 <= b <= d
                ):
                    # two ranges overlap or touch, so merge them
                    res.remove(rng_x)
                    res.remove(rng_y)
                    res.add((min(a, c), max(b, d)))
                    cont = True
                    break

    total = sum(b - a + 1 for a, b in res)

    print(total)


RAW_DATA = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""

DATA = parse_data(RAW_DATA.split("\n"))
solve_part_a(DATA)
solve_part_b(DATA)

# with your data
# FILE_PATH = "/your/file/path"
# RAW_DATA = file_to_list(FILE_PATH)
# DATA = parse_data(RAW_DATA)
# solve_part_a(DATA)
# solve_part_b(DATA)
