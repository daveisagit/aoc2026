"""Advent of code 2026
--- Day 4: Perilous Pier ---
"""


def file_to_list(filename: str):
    """Read text file to list of strings"""
    ENCODING = "utf-8"
    with open(filename, encoding=ENCODING) as f:
        lines = f.readlines()
    return [line.strip() for line in lines]


def get_min_ins_len(bc):
    for ins_len in range(1, len(bc) + 1):
        ok = True

        # for each congruence class within this instruction length
        # make sure we only have 1 fixed value
        for cc in range(ins_len):
            if not ok:
                break
            chars = set()
            idx = cc
            while True:
                # get the char at idx, quit if end of barcode
                try:
                    ch = bc[idx]
                except IndexError:
                    break

                # ignore any ?s
                if ch == "?":
                    idx += ins_len
                    continue

                # check char - we can only have 1 fixed char for this position
                chars.add(ch)
                if len(chars) > 1:
                    ok = False
                    break

                idx += ins_len

        # if all congruences classes have 0 or 1 fixed values
        # then we have a minimal length
        if ok:
            return ins_len


def solve_part_a(data) -> int:
    """Solve part A"""
    total = 0
    for bc in data:
        ins_len = get_min_ins_len(bc)
        total += ins_len
    print(total)


def solve_part_b(data) -> int:
    """Solve part B"""
    bc = "".join(data)
    print(get_min_ins_len(bc))


# or with your data
# FILE_PATH = "your/file/path"
# RAW_DATA = file_to_list(FILE_PATH)


RAW_DATA = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""

solve_part_a(RAW_DATA.split())

RAW_DATA = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""

solve_part_b(RAW_DATA.split())

# or with your data
# FILE_PATH = "/your/file/path"
# DATA = file_to_list(FILE_PATH)
# solve_part_a(DATA)
# solve_part_b(DATA)
