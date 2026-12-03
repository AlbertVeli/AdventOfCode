#!/usr/bin/env python3

import sys

with open(sys.argv[1]) as f:
    grid = f.read().splitlines()

#print(grid)

points = {
    (x, y)
    for y, row in enumerate(grid)
    for x, c in enumerate(row)
    if c == "#"
}

#print(points)

# Part 1, check all points
# for corners down right

total = 0

for x1, y1 in points:
    for x2, y2 in points:
        dx = x2 - x1
        dy = y2 - y1
        # Check diagonal down right
        if dx > 0 and dx == dy:
            # Check the other two corners
            if (x2, y1) in points and (x1, y2) in points:
                total += 1

print("Part 1:", total)

# part 2, rotate 90 degrees

total = 0

for x1, y1 in points:
    for x2, y2 in points:

        # Vector between two corners
        dx = x2 - x1
        dy = y2 - y1

        # Skip self
        if dx == 0 and dy == 0:
            continue

        # Rotate vector 90 degrees
        rx = -dy
        ry = dx

        # Check other two corners
        c = (x1 + rx, y1 + ry)
        d = (x2 + rx, y2 + ry)

        if c in points and d in points:
            total += 1

# Each square counts 4 times
# once for each corner
print("Part 2:", total // 4)
