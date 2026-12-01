#!/usr/bin/env python3

from collections import Counter
from math import prod

import sys
sys.path.append('../..')
import aoc

nums = aoc.line_of_ints(sys.argv[1])

# This was surprisingly hard to do in python3
# one way is to use sorted like this:
# snums = sorted(set(nums), key=nums.count, reverse=True)
# or you can use Counter, which is faster for large lists

cntr = Counter(nums)

def part1():
    return prod(n for n, _ in cntr.most_common(3))

def part2():
    return prod(n for n, _ in cntr.most_common()[-3:])

print('Part 1:', part1())
print('Part 2:', part2())
