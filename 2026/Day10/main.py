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
    assert part_1(data) == 48384
    assert part_2(data) == 21 * 16 * 34


def get_regions(data):
    regions = [[]]
    for line in data:
        if not line:
            regions.append([])
            continue
        regions[-1].append(line)
    return regions


def solve(start, region):
    q = [start]
    been = {start: 0}
    step = 1
    res = -1
    while q:
        nq = []
        for y, x in q:
            for dy, dx in dir_4:
                yy, xx = y + dy, x + dx
                if region[yy][xx] == "S" and res == -1:
                    res = step
                if (yy, xx) not in been and region[yy][xx] in ".S":
                    nq.append((yy, xx))
                    been[(yy, xx)] = step
        q = nq
        step += 1
    return res, been


def pprint(region, curr):
    been = {*curr}
    for y in range(len(region)):
        for x in range(len(region[0])):
            if (y, x) in been:
                print("O", end="")
            else:
                print(region[y][x], end="")
        print()


def precompute_region(region):
    def check(yy, xx, dir):
        dy, dx = dir
        step = 0
        while True:
            yy, xx = yy + dy, xx + dx
            if region[yy][xx] == "#":
                break
            step += 1
        return step

    mp = {}
    for y in range(len(region)):
        for x in range(len(region[0])):
            if region[y][x] == "#":
                continue
            mp[(y, x)] = [check(y, x, dir) for dir in dir_4]


def solve_2(starting_points, end_points, region):
    pre = precompute_region(region)
    print("precomputed")
    end_points = tuple(end_points)
    q = []
    heappush(q, tuple([1, tuple(starting_points)]))
    been = {tuple(starting_points)}
    while q:
        # for _ in range(3):
        step, points = heappop(q)
        moves = []
        # for dy, dx in dir_4:
        for dy, dx in dir_4:
            moves.append([])
            for y, x in points:
                yy, xx = y + dy, x + dx
                if region[yy][xx] in ".@S":
                    moves[-1].append((yy, xx))
                else:
                    moves[-1].append((y, x))
        for move in moves:
            move = tuple(move)
            # z = 0
            # for a, b in zip(move, end_points):
            #     z += abs(a[0] - b[0])
            #     z += abs(a[1] - b[1])
            # if z < 4:
            #     print(move, end_points)
            #     pprint(region, move)
            if move == end_points:
                return step
                pprint(region, move)
            if move not in been:
                been.add(move)
                # print(move, paths)
                heappush(
                    q,
                    tuple(
                        [
                            step + 1,
                            move,
                        ]
                    ),
                )
                # nq.append(move)
        # print(been)
        # print(nq)
        # for z in nq:
        #     pprint(region, z)
    # print(moves)
    return -1


def calc(region, part_2=False):
    starting_points = []
    end_points = []
    for idxy, line in enumerate(region):
        for idxx, x in enumerate(line):
            if x == "@":
                starting_points.append((idxy, idxx))
            if x == "S":
                end_points.append((idxy, idxx))

    if not part_2:
        res = sum(solve(start, region)[0] for start in starting_points)
    else:
        res = solve_2(starting_points, end_points, region)
    print(res)
    return res


def part_1(data):
    regions = get_regions(data)
    res = prod(calc(region) for region in regions)
    print(res)
    return res


def part_2(data):
    regions = get_regions(data)
    res = prod(calc(region, True) for region in regions)
    print(res)
    return res


if __name__ == "__main__":
    set_debuger()

    part_test()
    data = read_data("input")
    print(part_1(data[:]))
    print(part_2(data[:]))
