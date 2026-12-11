#!/usr/bin/env python3

from sys import argv

acc = 2026

with open(argv[1]) as f:
    for line in f:
        line = line.strip()
        # Convert line to python syntax
        if " if " in line:
            instruction, condition = line.split(" if ")
            line = "if " + condition + ": " + instruction
        # and run it through python itself
        exec(line)

print("Part 1:", acc)
