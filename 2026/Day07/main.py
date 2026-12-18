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
    assert part_1(data) == (10185, 13797)
    assert part_2(data, "SHOVEL") == (10185, 13797)


class Point(NamedTuple):
    x: int
    y: int

    @classmethod
    def create(cls, pos: str):
        return Point(*[int(x) for x in pos.split(",")])

    def __neg__(self):
        return Point(-self.x, -self.y)

    def __add__(self, other):
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Point(self.x - other.x, self.y - other.y)

    def __floordiv__(self, other):
        return Point(self.x // other, self.y // other)


def parse(data):
    mp = defaultdict(list)
    for line in data:
        if line.find("is at") > 0:
            name, _, pos = line.partition(" is at ")
            mp[name].append(Point.create(pos))

        elif line.find("between") > 0:
            name, _, ab = line.partition(" is between ")
            a, _, b = ab.partition(" and ")
            mp[name].append(("b", a, b))

        else:
            name, _, diff_and_a = line.partition(" is ")
            diff, _, a = diff_and_a.partition(" from ")
            mp[name].append(("f", a, Point.create(diff)))
    return mp

# def between(a, b, c):
#     if a[-1].isdigit():

    

def parse_2(data):
    mp = defaultdict(dict)
    for idx, line in enumerate(data):
        if line.find("is at") > -1:
            name, _, pos = line.partition(" is at ")
            mp[name][idx] = Point.create(pos)

        elif line.find("between") > 0:
            name, _, ab = line.partition(" is between ")
            a, _, b = ab.partition(" and ")
            mp[name][idx] = ("b", a, b)
            mp[a][idx] = ("b1", name, b)
            mp[b][idx] = ("b2", a, name)

        else:
            name, _, diff_and_a = line.partition(" is ")
            diff, _, a = diff_and_a.partition(" from ")
            mp[name][idx] = ("f", a, Point.create(diff))
            mp[a][idx] = ("f", name, -Point.create(diff))

    return mp

def resolve_2(mp, x, been):
    if x not in mp:
        return None
    if isinstance(mp[x], Point):
        return mp[x]
    for idx, command in mp[x].items():
        if isinstance(command, Point):
            return command

        if idx in been:
            continue
        been.add(idx)
        if command[0] == "b":
            a = command[1] if isinstance(command[1], Point) else resolve_2(mp, command[1], been)
            b = command[2] if isinstance(command[2], Point) else resolve_2(mp, command[2], been)
            if not a or not b:
                print(command, a, b)
                continue
            res = (a + b) // 2

        elif command[0] == "b1":
            a = command[1] if isinstance(command[1], Point) else resolve_2(mp, command[1], been)
            b = command[2] if isinstance(command[2], Point) else resolve_2(mp, command[2], been)
            if not a or not b:
                print(command, a, b)
                continue
            res = a + (a - b)
        elif command[0] == "b2":
            a = command[1] if isinstance(command[1], Point) else resolve_2(mp, command[1], been)
            b = command[2] if isinstance(command[2], Point) else resolve_2(mp, command[2], been)
            if not a or not b:
                print(command, a, b)
                continue
            res = a - (a - b)

        else:
            a = command[1] if isinstance(command[1], Point) else resolve_2(mp, command[1], been)
            if not a:
                print(command, a)
                continue
            res = a + command[2]

        been.discard(idx)
        if res is None:
            continue
        mp[x] = res
        return res
    return None

def resolve(mp, x):
    if x not in mp:
        return None
    for command in mp[x]:
        if isinstance(command, Point):
            return command
        if command[0] == "b":
            a = command[1] if isinstance(command[1], Point) else resolve(mp, command[1])
            b = command[2] if isinstance(command[2], Point) else resolve(mp, command[2])
            if not a or not b:
                print(command, a, b)
                assert False
            res = (a + b) // 2
            mp[x] = res
            return res
        a = command[1] if isinstance(command[1], Point) else resolve(mp, command[1])
        res = a + command[2]
        mp[x] = res
        if not a:
            print(command, a)
            assert False
        return res


def part_1(data):
    mp = parse(data)

    res = resolve(mp, "SHOVEL")
    return res


def part_2(data, to_find = "X"):
    ...
    mp = parse_2(data)

    res = resolve_2(mp, to_find, set())
    return res
    # mp = parse(data)
    # print(mp["C"])
    # print(mp["D"])
    # # res = resolve(mp, "X")
    # # return res


if __name__ == "__main__":
    set_debuger()

    part_test()
    data = read_data("input")
    print(part_1(data[:]))
    print(part_2(data[:]))
