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
    assert part_1(data) == 6
    # assert part_2(data) == None


def part_1(data):
    mp = defaultdict(set)
    for line in data:
        a, _, b = line.partition("-")
        a, b = int(a), {int(x) for x in b.split(",")}
        mp[a].update(b)
        for x in b:
            mp[x].add(a)
    corners = [x for x in mp if len(mp[x]) == 2]
    print(corners)
    been = set(corners)
    q = corners[:]
    last = -1
    while q:
        next_q = []
        for next in q:
            for neig in mp[next]:
                if neig not in been:
                    next_q.append(neig)
                    been.add(neig)
                    last = neig
        q = next_q
    return last





    # for corner in corners:
    #     edges = [x for x in mp[corner]]
    #     for edge in edges:
    #         been = set()
    #         q = [edge]
    #         while True:
    #             w = q[:]
    #             q = []
    #             for point in w:
    #                 for next in mp[point]:
    #                     if len(mp[next]) != 3:
    #                         continue
    #                     if next not in been:
    #                         q.append(next)
    #                         been.add(next)
    #             if not q:
    #                 break
    #         print(corner, edge, len(been))





    

def next_edge(mp, x):
    ...

def part_2(data):
    mp = defaultdict(set)
    for line in data:
        a, _, b = line.partition("-")
        a, b = int(a), {int(x) for x in b.split(",")}
        mp[a].update(b)
        for x in b:
            mp[x].add(a)
    corners = [x for x in mp if len(mp[x]) == 2]
    id_to_point = dict()
    point_to_id = dict()
    id_to_point[corners[0]] = (0, 0)
    point_to_id[(0, 0)] = corners[0]
    edges = [x for x in mp[corners[0]]]
    edge = edges[0]
    id_to_point[edge] = (0, 1)
    point_to_id[(0, 1)] = edge
    q = [edge]
    while q:
        a = q.pop()
        y, x = id_to_point[a]
        for neig in mp[a]:
            if len(mp[neig]) == 3 and neig not in id_to_point:
                q.append(neig)
                id_to_point[neig] = y, x+1
                point_to_id[(y, x+1)] = neig
            if len(mp[neig]) == 2 and neig not in id_to_point:
                id_to_point[neig] = y, x+1
                point_to_id[(y, x+1)] = neig
    print(id_to_point)
    print(point_to_id)
    n = len(id_to_point)
    for i in range(n):
        y, x = i, 0
        for dx in range(n):
            for neig in mp[point_to_id[(y, x+dx)]]:
                if neig not in id_to_point:
                    id_to_point[neig] = (y+1, x+dx)
                    point_to_id[(y+1, x+dx)] = neig
    
    print(id_to_point)
    print(point_to_id)
    print(mp[1])
    print(mp[2])
    print(mp[3])
    print(id_to_point[1], id_to_point[2], id_to_point[3], id_to_point[2026])
    # 1 -> 47,30, 2 ->  29,59, 3 -> 56,35, then 2026 -> (41, 53)
    # 1 -> 0,0, 2 -> -18, 29, 3 -> 9, 5 then 2026 -> (-6, 23)

    # 1 -> (27, 36) 2 -> (9, 7) 3 -> (36, 31), 2026 -> (21, 13)
    # 1 -> (0, 0) 2 -> (-18, -29) 3 -> (9, -5) 2026 -> (-6, -23)
        

    return last


if __name__ == "__main__":
    set_debuger()

    part_test()
    data = read_data("input")
    print(part_1(data[:]))
    print(part_2(data[:]))
