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
        data = data.read().split("\n\n\n")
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
    # assert part_1(data) == 19472200
    assert part_2(data) == None

recs = {}
muns = {}
dirs = {}


def solve(start, ends, region):
    n,  m = len(region), len(region[0])
    q = [start]
    been = {start: 0}
    step = 1
    res = {}
    while q:
        nq = []
        for y, x in q:
            for dy, dx in dir_4:
                yy, xx = y + dy, x + dx
                if 0 > yy or yy >= n or 0 > xx or xx >= m:
                    continue
                if (yy, xx) in been:
                    continue
                if (yy, xx) in ends:
                    res[(yy, xx)] = step
                    continue
                if region[yy][xx] != "#":
                    nq.append((yy, xx))
                    been[(yy, xx)] = step
        q = nq
        step += 1
    return res

@functools.cache
def calc(mun):
    global muns
    mun = muns[mun]
    n,  m = len(mun), len(mun[0])
    points = [(0, m//2), (n//2, m-1), (n-1, m//2), (n//2, 0)]

    return {points[i]: solve(points[i], points, mun) for i in range(4)}


def fill(grid, rec, y, x):
    n,  m = len(rec), len(rec[0])
    for dy in range(n):
        for dx in range(m):
            grid[y+dy][x+dx] = rec[dy][dx]

def solve_grid(start, region, dirs, end_y=None, end_x=None):
    n,  m = len(region), len(region[0])
    q = [(0, start[0], start[1])]
    been = {start: 0}
    res = {}
    while q:
        step, (y, x), dir = heappop(q)
        for idx, (dy, dx) in enumerate(dir_4):
            if dirs[region[y][x]][dir][idx] == -1:
                continue
            yy, xx = y + dy, x + dx
            if 0 > yy or yy >= n or 0 > xx or xx >= m:
                continue
            if ((yy, xx), (dir+2)%4) in been:
                continue
            if end_y and end_y == yy:
                res[(yy, xx)] = step
            if end_x and end_x == xx:
                res[(yy, xx)] = step
            heappush(q, (step+dirs[region[y][x]][dir][idx],(yy, xx),(idx+2)%4))
            been[((yy, xx), (idx+2)%4)] = step + dirs[region[y][x]][dir][idx]
    return

@functools.cache
def rec_solve(grid, lvl):
    if lvl == 8:
        dirs = calc(grid)
        return dirs

    grid = recs[grid]
    n,  m = len(grid), len(grid[0])

    n_grid = [[None for _ in range(m)] for _ in range(n)]
    for idy in range(n):
        for idx in range(m):
            n_grid[idy][idx] = rec_solve(grid[idy][idx], lvl+1)
    return 
    print(n_grid)


def part_1(data, start = "T"):
    global recs, muns, dirs
    recs = {}
    muns = {}
    dirs = {}
    for room in data:
        name, rec, mun = room.split("\n\n")
        name = name[6]
        recs[name] = rec.splitlines()
        muns[name] = mun.splitlines()
        dirs[name] = calc(name)

    n, m = len(recs[start]), len(recs[start][0]) 
    # grid = [["" for _ in range(m*m)] for _ in range(n*n)]
    # for idy, line in enumerate(recs[start]):
    #     for idx, val in enumerate(line):
    #         fill(grid, recs[val], idy*n, idx*m)


    rec_solve("T", 7)
    # for i in range(n*n):
    # for grid in mun
    #     print()
    #     print(f"indx {i}")
    #     w = solve_grid(((i, 0), 3), grid, dirs)
    #     w = solve_grid(((0, i), 2), grid, dirs)
        # w = solve_grid(((i, m), 1), grid, dirs)
        # w = solve_grid(((n, i), 0), grid, dirs)
        
        


def part_2(data):
    ...


if __name__ == "__main__":
    set_debuger()

    part_test()
    data = read_data("input")
    print(part_1(data[:]))
    print(part_2(data[:]))
