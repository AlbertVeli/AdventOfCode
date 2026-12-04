#!/usr/bin/env python3

import sys


def minimum_pattern_length(barcode):
    # Keep the original positions of the known colors.
    known = [(i, color) for i, color in enumerate(barcode) if color != "?"]

    # Try pattern lengths from shortest to longest.
    for length in range(1, len(barcode) + 1):
        colors = {}
        for i, color in known:
            # Colors that map to the same pattern position must match.
            if colors.setdefault(i % length, color) != color:
                break
        else:
            # This runs only if the loop found no conflict.
            return length


with open(sys.argv[1]) as f:
    barcodes = f.read().splitlines()

print("Part 1:", sum(minimum_pattern_length(barcode) for barcode in barcodes))

# Part 2, concatenate all barcodes
barcode = "".join(barcodes)

print("Part 2:", minimum_pattern_length(barcode))
