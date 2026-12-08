#!/usr/bin/env python3

import sys
from math import isqrt

# AI came up with this algorithm.
# It is only needed in part 2.
# Part 1 can use a naive algorithm
# that expands the whole "keystream"
# but this works for both parts.
def derive_character(seed, pos):
    size = len(seed)

    # Trace the character backwards until it belongs to the seed.
    while pos >= size:
        # Position relative to the end of the original seed.
        k = pos - size

        # Each step appends n characters, so the total number of
        # appended characters after step n is n*(n+1)/2.
        # Invert this triangular number formula to find the step
        # in which the character at pos was appended.
        n = (isqrt(8*k + 1) + 1) // 2

        # Subtract the number of characters appended before step n
        # to get the offset within the reversed substring.
        offset = k - n*(n-1)//2

        # Step n copies positions n-1 through 2*n-2 in reverse order.
        # Map the offset back to its original position.
        pos = 2*n - 2 - offset

    return seed[pos]

def derive_password(seed, start, length):
    # Convert to zero-based indexing.
    start -= 1

    # Derive each password character independently.
    password = ""
    for pos in range(start, start + length):
        password += derive_character(seed, pos)

    return password

with open(sys.argv[1]) as f:
    params = dict(line.strip().split(": ", 1) for line in f if line.strip())

seed = params["Seed"]
start = int(params["Password start"])
length = int(params["Password length"])

print("Part 1:", derive_password(seed, start, length))
print("Part 2:", derive_password(seed, start + 10**14, length))
