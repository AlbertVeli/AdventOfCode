#!/usr/bin/env python3

import sys
from sympy import linsolve, Symbol

def unknown(unknowns, name, axis):
    # Each location has one unknown per axis (0 = x, 1 = y).
    # Create it the first time it is seen, and reuse it afterwards.
    key = (name, axis)

    if key not in unknowns:
        unknowns[key] = Symbol("%s_%d" % (name, axis))

    return unknowns[key]

def build_equations(lines):
    # Turn every instruction into one linear equation per axis.
    # Each equation is meant to equal zero.
    # Returns the unknowns and the equations for the x and y axes.
    unknowns = {}
    equations = [[], []]

    for line in lines:
        # "NAME is <instruction>" -> name and the words of the instruction
        name, instruction = line.strip().split(" is ")
        words = instruction.split()

        # x and y are handled in the same way, one equation for each
        for axis in range(2):
            this = unknown(unknowns, name, axis)

            if words[0] == "at":
                # Absolute coordinates: A = value
                value = int(words[1].split(",")[axis])
                equation = this - value

            elif words[0] == "between":
                # Midpoint: 2C = A + B
                first = unknown(unknowns, words[1], axis)
                second = unknown(unknowns, words[3], axis)
                equation = 2 * this - first - second

            else:
                # Relative coordinates: B = A + offset
                offset = int(words[0].split(",")[axis])
                origin = unknown(unknowns, words[2], axis)
                equation = this - origin - offset

            equations[axis].append(equation)

    return unknowns, equations

def solve(lines):
    # Solve all instructions at once and return a dict that maps
    # (name, axis) to its coordinate. Locations that can not be pinned
    # down to a single value are left out.
    unknowns, equations = build_equations(lines)
    results = {}

    for axis in range(2):
        # Solve each axis independently.
        variables = {
            name: symbol
            for (name, a), symbol in unknowns.items()
            if a == axis
        }

        # linsolve returns a set with one solution (a tuple with a value for
        # each variable), or an empty set if the equations contradict.
        solutions = linsolve(
            equations[axis], list(variables.values())
        )

        if not solutions:
            continue

        # Store only uniquely determined coordinates. A value that is still
        # an expression (not a number) depends on a free variable.
        for name, value in zip(variables, next(iter(solutions))):
            if value.is_number:
                results[name, axis] = value

    return results


# main
# Read the instructions from the file given on the command line
with open(sys.argv[1]) as f:
    results = solve(f)

print(results)

# Part 1 looks for the SHOVEL, part 2 for the buried X
for part, target in enumerate(("SHOVEL", "X"), 1):
    x = results.get((target, 0))
    y = results.get((target, 1))

    if x is None or y is None:
        print("Part %d: %s not found" % (part, target))
    else:
        print("Part %d: %s,%s" % (part, x, y))
