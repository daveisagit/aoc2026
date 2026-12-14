"""Advent of code 2026
--- Day 2: Fulminating Farmland ---
"""

from collections import Counter


def parse_data(raw_data):
    """Parse the input"""
    return raw_data


def file_to_string(filename: str):
    """Read whole file as string"""
    with open(filename, encoding="utf-8") as f:
        content = f.read()
    return content


def get_dist(pgm):
    total_d = 0
    cwp_i = 0
    for nwp in pgm:
        nwp_i = "roygbv".index(nwp)
        d = nwp_i - cwp_i
        if d <= 0:
            d += 6
        total_d += d
        cwp_i = nwp_i
    return total_d


def solve_part_a(data) -> int:
    """Solve part A"""
    print(get_dist(data))


def solve_part_b(data) -> int:
    """Solve part B"""
    cnt = Counter(data)
    pgm = ""
    # red then reverse for max distance
    for wp in "oygbvr"[::-1]:
        s = "".join([wp] * cnt[wp])
        pgm += s
    print(get_dist(pgm))


solve_part_a("roygbv")
solve_part_a("vbgyor")
solve_part_a("vvvvvv")

solve_part_b("rvvvbg")
solve_part_b("groovyyoyo")
solve_part_b("roygbvroygbvroygbv")


# or with your data
# FILE_PATH = "/your/file/path"
# RAW_DATA = file_to_string(FILE_PATH)
# DATA = parse_data(RAW_DATA)
# solve_part_a(DATA)
# solve_part_b(DATA)
