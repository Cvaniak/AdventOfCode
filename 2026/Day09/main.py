import argparse
import bisect
import collections
import functools
import itertools
import math
import operator
from collections import Counter, defaultdict, deque
from heapq import heappop, heappush
from itertools import combinations, permutations, product
from math import lcm
from typing import NamedTuple
from functools import partial

import parse
from rich import print
import inspect

debug_space = False


class Debuger:
    levels: set[str] = set()
    excluded_parts: set[str] = set()
    state: bool = True

    def _print(self, *args, lvl="", **kwargs):
        if not self.state:
            return

        if self.levels and lvl not in self.levels:
            return

        c1, c2 = inspect.stack()[1].function, inspect.stack()[2].function
        if c1 in self.excluded_parts or c2 in self.excluded_parts:
            return

        print(f" ▄▄▄▄▄ {lvl} ▄▄▄▄▄ ")
        print("  ", end="")
        print(*args, **kwargs)

    def __getattr__(self, lvl):
        return functools.partial(self._print, lvl=lvl)

    def __call__(self, *args, **kwargs):
        self._print(lvl="0", *args, **kwargs)

    def set_levels(self, lvls):
        if not lvls:
            return
        for lvl in lvls.split(","):
            self.levels.add(lvl)

    def exclude_parts(self, parts):
        for part in parts:
            self.excluded_parts.add(f"part_{part}")

    def turn_on_off(self, state):
        self.state = state


dbg = Debuger()


def set_debuger():
    global dbg
    parser = argparse.ArgumentParser()
    parser.add_argument("-d", "--debug", nargs="?", default=None, help="Debug List")
    parser.add_argument(
        "-n", "--nodebug", action="store_false", help="Remove default debug"
    )
    parser.add_argument(
        "-p",
        "--excludepart",
        nargs="?",
        default="",
    )
    args = parser.parse_args()
    dbg.set_levels(args.debug)
    dbg.turn_on_off(args.nodebug)
    dbg.exclude_parts(args.excludepart)


# ===== ^^ DEBUGER ^^ =====

wsen = {"E": (1, 0), "S": (0, -1), "W": (-1, 0), "N": (0, 1)}
dir_4 = [(-1, 0), (0, 1), (1, 0), (0, -1)]
dir_4c = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
dir_8 = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def prod(factors):
    return functools.reduce(operator.mul, factors, 1)


def read_data(file_name):
    with open(file_name + ".txt", "r", newline=None) as data:
        data = data.read().splitlines()
        return data


def load_int_lines(data):
    data = data[:]
    for idx, i in enumerate(data):
        data[idx] = [int(x) for x in i]
    return data


def load_ints_seperated(data, sep=","):
    return list(map(int, data.split(sep)))


def parser(data):
    pattern = "{test} foo {test1:d}"
    match = parse.search(pattern, data)
    match.named


class Matrix:
    data: list[list[int]]
    n: int
    m: int

    def __init__(self, data) -> None:
        self.data = data
        self.n = len(data)
        self.m = len(data[0])

    def s_get(self, y, x, default=None):
        if 0 > y or y >= self.n or 0 > x or x >= self.m:
            return default
        return self.data[y][x]

    def s_set(self, y, x, value):
        if 0 > y or y >= self.n or 0 > x or x >= self.m:
            return
        self.data[y][x] = value


# ===== ^^ PART OF TEMPLATE ^^ =====


def part_test():
    data = read_data("test")
    assert part_1(data) == 1853455
    # assert part_2(data) == 2663193


class Vector(NamedTuple):
    y: int
    x: int

    def __neg__(self):
        return Vector(-self.y, -self.x)

    def __add__(self, other):
        return Vector(self.y + other.y, self.x + other.x)


class Block(NamedTuple):
    y: int
    x: int
    outward: set[Vector]


def block(vector, x, y):
    return Block(x, y, vector)


# types = {
#     "#": Block,
#     "|": partial(block, {Vector(1, 0), Vector(-1, 0)}),
#     "-": partial(block, {Vector(0, 1), Vector(0, -1)}),
#     "L": partial(block, {Vector(1, 0), Vector(0, 1)}),
#     "J": partial(block, {Vector(1, 0), Vector(0, -1)}),
#     "F": partial(block, {Vector(-1, 0), Vector(0, 1)}),
#     "7": partial(block, {Vector(-1, 0), Vector(0, -1)}),
# }
types = {
    "": None,
    ".": None,
    "#": frozenset(),
    "|": frozenset([Vector(1, 0), Vector(-1, 0)]),
    "-": frozenset([Vector(0, 1), Vector(0, -1)]),
    "L": frozenset([Vector(-1, 0), Vector(0, 1)]),
    "J": frozenset([Vector(-1, 0), Vector(0, -1)]),
    "F": frozenset([Vector(1, 0), Vector(0, 1)]),
    "7": frozenset([Vector(1, 0), Vector(0, -1)]),
}

vectors_to_type = {v: t for t, v in types.items()}
del vectors_to_type[None]
del vectors_to_type[frozenset()]


def deduct(data):
    data = [list(line) for line in data]
    n, m = len(data), len(data[0])
    board = defaultdict(str)
    for y in range(n):
        for x in range(m):
            board[(y, x)] = data[y][x]

    changes = True
    while changes:
        changes = False
        for y in range(n):
            for x in range(m):
                if data[y][x] != ".":
                    continue

                # Add matching
                vectors = frozenset(
                    {
                        Vector(dy, dx)
                        for dy, dx in dir_4
                        if types[board[(y + dy, x + dx)]]
                        and -Vector(dy, dx) in types[board[(y + dy, x + dx)]]
                    }
                )
                point = vectors_to_type.get(vectors, None)
                if point:
                    changes = True
                    data[y][x] = point
                    board[(y, x)] = point

                # Add corners
                corners = frozenset(
                    {
                        Vector(dy, dx)
                        for dy, dx in dir_4
                        if board.get((y + dy, x + dx), None) in ["."]
                        # and board[(y + dy, x + dx)] is not frozenset()
                        # and -Vector(dy, dx) not in types[board[(y + dy, x + dx)]]
                    }
                ) | frozenset(
                    {
                        -Vector(dy, dx)
                        for dy, dx in dir_4
                        if board.get((y + dy, x + dx), None) not in ["#", ".", None]
                        and types[board[(y + dy, x + dx)]]
                        and -Vector(dy, dx) not in types[board[(y + dy, x + dx)]]
                    }
                )
                point = vectors_to_type.get(corners | vectors, None)
                if point:
                    changes = True
                    data[y][x] = point
                    board[(y, x)] = point

                # Add forced
                single = [
                    Vector(dy, dx)
                    for dy, dx in dir_4
                    if board.get((y + dy, x + dx), None) in ["."]
                    # and board[(y + dy, x + dx)] is not frozenset()
                    # and -Vector(dy, dx) not in types[board[(y + dy, x + dx)]]
                ]
                blocked = [
                    Vector(dy, dx)
                    for dy, dx in dir_4
                    if board.get((y + dy, x + dx), None) not in ["."]
                    and (
                        not board.get((y + dy, x + dx), None)
                        or (
                            types[board[(y + dy, x + dx)]] is not None
                            and -Vector(dy, dx) not in types[board[(y + dy, x + dx)]]
                        )
                    )
                ]
                # if (y, x) == (121, 89):
                if (y, x) == (121, 90):
                    print(vectors, corners, single, blocked)
                    print(board.get((y, x - 1)))
                    print(
                        y,
                        x,
                        board[(y, x)],
                        data[y][x - 2],
                        data[y][x - 1],
                        data[y][x],
                        data[y][x + 1],
                    )

                if len(single) > 2 or len(blocked) != 2:
                    continue

                point = vectors_to_type.get(frozenset(single), None)
                if point:
                    changes = True
                    data[y][x] = point
                    board[(y, x)] = point

                if len(single) != 1 or len(blocked) != 2:
                    continue

                single_and_blocked = frozenset(
                    [single[0], -(single[0] + blocked[0] + blocked[1])]
                )
                point = vectors_to_type.get(single_and_blocked, None)
                if point:
                    changes = True
                    data[y][x] = point
                    board[(y, x)] = point
    return data, board


def calc(board):
    mp = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13, "": 0, "#": 0, ".": 0}
    res = 0
    for (y, x), v in board.items():
        res += (1 + y + x * 1000) * mp[v]
    return res


def part_1(data):
    data, board = deduct(data)
    for i in range(len(data)):
        print("".join(data[i]))
    return calc(board)


def part_2(data):
    data, board = deduct(data)
    return calc(board)


if __name__ == "__main__":
    set_debuger()

    part_test()
    data = read_data("input")
    print(part_1(data[:]))
    print(part_2(data[:]))
