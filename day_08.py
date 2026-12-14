"""Advent of code 2026
--- Day 8: Word Pass ---
"""

import re
from functools import cache
from math import ceil, sqrt


def file_to_list(filename: str):
    """Read text file to list of strings"""
    ENCODING = "utf-8"
    with open(filename, encoding=ENCODING) as f:
        lines = f.readlines()
    return [line.strip() for line in lines]


def parse_data(raw_data):
    """Parse the input"""
    sr = re.search(r".+:\s(.+)", raw_data[0])
    seed = sr.group(1)
    sr = re.search(r".+:\s(.+)", raw_data[1])
    start = int(sr.group(1))
    sr = re.search(r".+:\s(.+)", raw_data[2])
    length = int(sr.group(1))
    return seed, start, length


def solve_part_a(data) -> int:
    """Solve part A"""
    s, start, length = data
    rl = start + length
    i = 1
    while len(s) < rl:
        x = s[i - 1 : 2 * i - 1]
        s += x[::-1]
        i += 1
    print(s[start - 1 : rl - 1])


def solve_part_b(data) -> int:
    """Solve part B"""

    # Getting a character at a given location

    # say seed length (SL) = 5
    #          1         2         3         4
    # 1234567890123456789012345678901234567890
    # sssss     .                 .
    # 1    1    .                 .
    #  22   22  .                 .
    #   333   333                 .
    #    4444   .4444             .
    #     55555 .    55555        .
    #      666666         666666  .
    #       7777777             7777777
    #           o     <---        o

    # Given position x, determine the block (n) in which x resides
    # by completing the square on the triangle number formula, x = n(n+1)/2
    # n = sqrt(8x+1) and round up to nearest odd
    # then n=(n-1)/2 to get the block(n).

    # Get the offset (from the right) inside the block as Tn + SL - x
    # For example (see o in the diagram) x=29 => n=7, Tn=28, offset = 28+5-29 = 4
    # New location x' = n + offset (eg. 7+4 = 11)
    #
    # 2nd iteration
    # x=11, is in block (n=3), Tn=6, offset = 6+5-11 = 0
    # New location x'' = 3+0 = 3
    #
    # Stop when x is inside the seed and return (seed[x-1])
    # e.g. 3rd char at seed[2]

    @cache
    def get_char_at_x(x):
        if x <= SL:
            return seed[x - 1]

        n = ceil(sqrt(8 * (x - SL) + 1))
        if n % 2 == 0:
            n += 1
        n = (n - 1) // 2
        tn = n * (n + 1) // 2
        offset = tn + SL - x
        x2 = n + offset
        return get_char_at_x(x2)

    seed, start, length = data
    inc = 100000000000000
    SL = len(seed)
    start += inc
    print("".join(get_char_at_x(num) for num in range(start, start + length)))


RAW_DATA = """Seed: abcde
Password start: 60
Password length: 8"""
DATA = parse_data(RAW_DATA.split("\n"))

solve_part_a(DATA)
solve_part_b(DATA)

# with your data
# FILE_PATH = "/your/file/path"
# RAW_DATA = file_to_list(FILE_PATH)
# DATA = parse_data(RAW_DATA)
# solve_part_a(DATA)
# solve_part_b(DATA)
