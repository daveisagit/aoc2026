"""Advent of code 2026
--- Day 7: Lava Flows ---
"""

import re
from fractions import Fraction
from functools import cache
from operator import add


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
        if "is at" in line:
            sr = re.search(r"(.+) is at (-?\+?\d+),(-?\+?\d+)", line)
            ins = ("A", sr.group(1), int(sr.group(2)), int(sr.group(3)))
        if "from" in line:
            sr = re.search(r"(.+) is (-?\+?\d+),(-?\+?\d+) from (.+)", line)
            ins = ("R", sr.group(1), int(sr.group(2)), int(sr.group(3)), sr.group(4))
        if "between" in line:
            sr = re.search(r"(.+) is between (.+) and (.+)", line)
            ins = ("M", sr.group(1), sr.group(2), sr.group(3))

        data.append(ins)

    return data


def solve_part_a(data) -> int:
    """Solve part A"""

    @cache
    def get_loc(id):
        ins = data[id]
        if ins[0] == "A":
            return (ins[2], ins[3])
        if ins[0] == "R":
            v = (ins[2], ins[3])
            r_id = ins[4]
            fc = get_loc(r_id)
            return tuple(map(add, fc, v))
        if ins[0] == "M":
            a_id = ins[2]
            b_id = ins[3]
            a = get_loc(a_id)
            b = get_loc(b_id)
            return (a[0] + b[0]) // 2, (a[1] + b[1]) // 2

    data = {i[1]: i for i in data}

    print(",".join(str(v) for v in get_loc("SHOVEL")))


def solve_part_b(data) -> int:
    """Solve part B"""

    # Each instruction is an equation represented as a row
    # in the gaussian elimination process.

    # We don't need to use a matrix with lots of zeros,
    # instead a row is dict of variable coefficients
    # x,y are the auxiliary columns.

    # We do not need to solve the whole system
    # just the value for X

    def add_instruction(row, x, y):

        # convert values to fractions and ignore zeros
        # and reduce any referenced variables in it
        row = {k: Fraction(v) for k, v in row.items() if v}
        row, x, y = reduce_row(row, Fraction(x), Fraction(y))

        # get the first variable in the row
        # this will be our pivot variable
        pv = next(iter(row))

        # we want to divide through by this coefficient so that the
        # pivot variable coefficient is 1.
        m = row[pv]
        row = {k: v / m for k, v in row.items()}

        # save the reduced row in the pivots dict
        pivot_variables[pv] = (row, x / m, y / m)

    def reduce_row(row, x, y):
        # we aim to zero all the coefficients left of the pivot
        # in terms of using a dict, that means all the previous
        # pivot variables.

        for pv, (vars, pv_x, pv_y) in pivot_variables.items():
            # if the row being reduced does not reference this pivot variable
            # then no reduction is required
            if pv not in row:
                continue

            # otherwise attempt to zero the matching coefficient in the row
            # by subtracting a multiple of the pivot equation
            # and similarly adjust the other coefficients in this row
            m = row[pv]
            for k, v in vars.items():
                row[k] = row.get(k, 0) - m * v
                # remove if zero
                if row[k] == 0:
                    del row[k]

            # as well as the auxiliary values for this pivot row
            x -= m * pv_x
            y -= m * pv_y

        return row, x, y

    pivot_variables = {}

    # add each instruction to the matrix
    for ins in data:
        typ = ins[0]
        loc = ins[1]
        if typ == "A":
            add_instruction({loc: 1}, ins[2], ins[3])
        if ins[0] == "R":
            # ref->loc vector is loc-ref
            # which gives the aux
            ref = ins[4]
            row = {loc: 1, ref: -1}
            add_instruction(row, ins[2], ins[3])
        if ins[0] == "M":
            # the midpoint is the average of the two points
            # m=(a+b)/2, so -1/2 for a and b, gives net zero
            add_instruction(
                {loc: 1, ins[2]: Fraction(-1, 2), ins[3]: Fraction(-1, 2)}, 0, 0
            )

    # Having added all the rows/equations given,
    # we just need to reduce the "X" row.

    # Creating a row where -X = 0,0
    # means after it is reduced (nothing on the LHS)
    # we would of effectively adding X to both sides
    # so the auxiliary columns must be what X equals
    _, x, y = reduce_row({"X": Fraction(-1)}, Fraction(0), Fraction(0))
    print(f"{int(x)},{int(y)}")


RAW_DATA = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""

DATA = parse_data(RAW_DATA.split("\n"))
solve_part_a(DATA)

# Part B has no example, so with your data
# FILE_PATH = "/your/file/path"
# RAW_DATA = file_to_list(FILE_PATH)
# DATA = parse_data(RAW_DATA)
# solve_part_b(DATA)
