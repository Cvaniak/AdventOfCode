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
    assert part_1(data) == 3545
    assert part_2(data) == 40


def solve(data, num):
    acc = num
    for line in data:
        line = line if line.find("if") <= 0 else line + "else acc"
        acc = eval(line[6:])
    return acc


def part_1(data):
    return solve(data, 2026)


# a = 0 / 0
# a + 1 / 1

# a - 1 if a > x / 1

# acc = 1 - acc if acc < 1 // 1 - acc
# acc = acc + 1 // acc - 1
# acc = 1


def part_2(data):
    acc = 2026
    acc_list = [2026]
    for line in data[::-1]:
        line = line[6:]
        new_acc_list = set()
        a, _, b = line.partition(" if ")

        op = " + "
        if a.find(op) == -1:
            op = " - "
        x, _, y = a.partition(op)
        is_numeric = x.strip("-").isnumeric()
        if is_numeric:
            x = int(x)
        else:
            y = int(y)

        comp = " < ", operator.lt
        if b.find(comp[0]) == -1:
            comp = " > ", operator.gt
        _, _, num = b.partition(comp[0])

        if b:
            num = int(num)

        for acc in acc_list:
            # print(f"xy {op=}, {a=}, {x=}, {y=}")
            if is_numeric:
                prev = x - acc if op == " - " else acc - x
            else:
                prev = acc + y if op == " - " else acc - y

            if not b:
                new_acc_list.add(prev)
                continue

            if not comp[1](acc, num):
                new_acc_list.add(acc)
            if comp[1](prev, num):
                new_acc_list.add(prev)

        acc_list = new_acc_list
        print(len(acc_list))
    return len(acc_list)


if __name__ == "__main__":
    set_debuger()

    part_test()
    data = read_data("input")
    print(part_1(data[:]))
    print(part_2(data[:]))
