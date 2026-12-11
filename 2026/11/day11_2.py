#!/usr/bin/env python3

from sys import argv

# Part 2 was solved using AI assistance

def parse_input(lines):
    program = []

    for line in lines:
        instruction, _, condition = line.strip().partition(" if ")

        if not instruction:
            continue

        # After "acc =", the addition form starts with "acc" and the
        # subtraction form starts with the integer operand.
        tokens = instruction.split()
        addition = tokens[2] == "acc"
        if addition:
            x = int(tokens[4])
        else:
            x = int(tokens[2])

        op, y = None, None
        if condition:
            _, op, y = condition.split()
            y = int(y)

        # op and y hold the comparison and threshold, or None for both
        # when the instruction runs unconditionally.
        program.append((addition, x, op, y))

    return program


def part1(program):
    acc = 2026

    for addition, x, op, y in program:
        # Test the condition against the accumulator before updating it.
        if op == "<" and acc >= y:
            continue
        if op == ">" and acc <= y:
            continue

        if addition:
            acc = acc + x
        else:
            acc = x - acc

    return acc


def merge(intervals):
    # Sorting by lower bound makes the last merged interval the only
    # possible match for the next one.
    result = []

    for lo, hi in sorted(intervals):
        # Discard empty intervals.
        if lo > hi:
            continue

        # Merge overlapping or adjacent intervals.
        if result and lo <= result[-1][1] + 1:
            a, b = result[-1]
            result[-1] = (a, max(b, hi))
        else:
            result.append((lo, hi))

    return result


def part2(program):
    # Start with the one acceptable final value. Each pair is an inclusive
    # interval of integers, so a singleton has equal endpoints.
    intervals = [(2026, 2026)]

    # At each step, intervals describes the values allowed immediately
    # after this instruction. Recover the values allowed before it.
    for addition, x, op, y in reversed(program):
        previous = []

        for lo, hi in intervals:
            # Undo addition by subtracting x. The map x - acc is its own
            # inverse and reverses the order of the endpoints.
            if addition:
                a = lo - x
                b = hi - x
            else:
                a = x - hi
                b = x - lo

            # If the instruction ran, intersect the inverted range [a, b]
            # with the inputs that pass the condition. If it was skipped,
            # acc stayed the same, so intersect [lo, hi] with the inputs
            # that fail the condition. The strict bounds exclude y from
            # the executed branch by using y - 1 or y + 1.
            if op == "<":
                previous.append((a, min(b, y - 1)))
                previous.append((max(lo, y), hi))
            elif op == ">":
                previous.append((max(a, y + 1), b))
                previous.append((lo, min(hi, y)))
            else:
                previous.append((a, b))

        # Different branches can reach the same values. Merge their ranges
        # so each candidate is counted just once.
        intervals = merge(previous)

    # Count all integers in the remaining intervals.
    return sum(hi - lo + 1 for lo, hi in intervals)


# --- main ---

with open(argv[1]) as f:
    program = parse_input(f)

print("Part 1:", part1(program))
print("Part 2:", part2(program))
