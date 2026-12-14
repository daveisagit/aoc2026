"""Advent of code 2026
--- Day 1: Dusty Shed ---
"""

from collections import Counter
from math import prod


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
        d = int(line)
        data.append(d)
    return data


def solve_part_a(data) -> int:
    """Solve part A"""
    cnt = Counter(data)
    top_3 = cnt.most_common(3)
    top_3 = (x for x, _ in top_3)
    print(prod(top_3))


def solve_part_b(data) -> int:
    """Solve part B"""
    cnt = Counter(data)
    bottom_3 = sorted(cnt.items(), key=lambda x: x[1])[:3]
    bottom_3 = (x for x, _ in bottom_3)
    print(prod(bottom_3))


RAW_DATA = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76"""

# or with your data
# FILE_PATH = "/your/file/path"
# RAW_DATA = file_to_list(FILE_PATH)
# DATA = parse_data(RAW_DATA)

DATA = parse_data(RAW_DATA.split())

solve_part_a(DATA)
solve_part_b(DATA)
