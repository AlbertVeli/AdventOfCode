#!/usr/bin/env python3

import sys
sys.path.append('../..')
import aoc

program = aoc.input_string(sys.argv[1])

# Part 1, follow original program

colors = "roygbv"
offset = 0
total = 0

for c in program:
    target = colors.index(c)
    # Calculate forward distance, wrapping around
    distance = (target - offset - 1) % 6 + 1
    total += distance
    offset = target

print("Part 1:", total)

# Part 2, rearrange instructions to maximize each move

# Count number of occurences of each color
counts = [program.count(c) for c in colors]

# Start at the red waypoint
offset = 0
total = 0

# Visit colors in reverse order: r, v, b, g, y, o.
# This ensures that we always select the color
# with the longest possible forward distance.
for target in [0, 5, 4, 3, 2, 1]:
    n = counts[target]

    if n:
        # Distance to the first waypoint of this color
        distance = (target - offset - 1) % 6 + 1
        # Every subsequent instruction of the same
        # color requires a full cycle of 6 steps.
        total += distance + (n - 1) * 6
        offset = target

print("Part 2:", total)
