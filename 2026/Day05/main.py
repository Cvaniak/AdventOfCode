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
    assert part_1(data) == 4268
    assert part_2(data) == 35332647

def bksp(x):
    a = x[:-1]
    if not a:
        return "0"
    return a

def m_oct(x):
    a = oct(int(x))[2:]
    if len(a) > 4:
        return x
    return a

def div(x, y):
    return str(int(y)//x)

def mul(x, y):
    a = str(int(y)*x)
    if len(a) > 4:
        return y
    return a

def add(x, y):
    if y == "0":
        return x
    a = y+x
    if len(a) > 4:
        return y
    return a

def rep(x, y, z):
    return str(int(z.replace(x, y)))

def parse(raw):
    commands = []
    for command in raw:
        if command == "bksp":
            commands.append(bksp)
        elif command == "oct":
            commands.append(m_oct)
        elif command.startswith("/"):
            commands.append(partial(div, int(command[1:])))
        elif command.startswith("*"):
            commands.append(partial(mul, int(command[1:])))
        elif "->" in command:
            a, _,  b = command.partition("->")
            commands.append(partial(rep, a, b))
        else:
            commands.append(partial(add, command))
    return commands
    

def single(commands, nums):
    new_curr = set()
    for x, command in itertools.product(nums, commands):
        new_curr.add(command(x))
    return new_curr


def part_1(data):
    line = data[0]
    commands = parse([x[1:-1] for x in line.split(" ")])
    curr = {"0"}
    for _ in range(3):
        new_curr = single(commands, curr)
        curr = new_curr

    a = sum([int(x) for x in curr])
    return a


def part_2(data):
    line = data[0]
    commands = parse([x[1:-1] for x in line.split(" ")])
    curr = {"0"}
    while True:
        new_curr = single(commands, curr)
        if len(new_curr) == len(curr):
            break
        curr = new_curr

    a = sum([int(x) for x in curr])
    return a


if __name__ == "__main__":
    set_debuger()

    part_test()
    data = read_data("input")
    print(part_1(data[:]))
    print(part_2(data[:]))
