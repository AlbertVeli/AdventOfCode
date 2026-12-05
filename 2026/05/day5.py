#!/usr/bin/env python3

import sys
from dataclasses import dataclass


PART1_PRESS_LIMIT = 3
PART2_DISPLAY_LIMIT = 9999


@dataclass(frozen=True)
class Button:
    operation: str
    operands: tuple[str, ...] = ()

    def apply(self, value: int) -> int:
        match self.operation:
            case "append":
                digits = self.operands[0]
                if value == 0:
                    return int(digits)
                return int(f"{value}{digits}")
            case "multiply":
                return value * int(self.operands[0])
            case "divide":
                return value // int(self.operands[0])
            case "replace":
                source, replacement = self.operands
                return int(str(value).replace(source, replacement))
            case "oct":
                return int(format(value, "o"))
            case "bksp":
                return value // 10
            case _:
                raise ValueError(f"Unknown button operation: {self.operation}")


def parse_button(token: str) -> Button:
    label = token[1:-1]
    if label in ("oct", "bksp"):
        return Button(label)
    if "->" in label:
        source, replacement = label.split("->")
        return Button("replace", (source, replacement))
    if label.startswith("*"):
        return Button("multiply", (label[1:],))
    if label.startswith("/"):
        return Button("divide", (label[1:],))
    return Button("append", (label,))


def reachable_values(buttons, *, max_presses=None, max_display=None):
    reachable = {0}
    new_values = {0}
    presses = 0

    while new_values:
        if max_presses is not None and presses >= max_presses:
            break

        next_values = set()
        for value in new_values:
            for button in buttons:
                next_value = button.apply(value)
                if max_display is not None and next_value > max_display:
                    continue
                next_values.add(next_value)

        new_values = next_values - reachable
        reachable.update(new_values)
        presses += 1

    return reachable


def part1(buttons):
    return sum(reachable_values(buttons, max_presses=PART1_PRESS_LIMIT))


def part2(buttons):
    return sum(reachable_values(buttons, max_display=PART2_DISPLAY_LIMIT))


# main
with open(sys.argv[1]) as input_file:
    buttons = [parse_button(token) for token in input_file.readline().split()]

print("Part 1:", part1(buttons))
print("Part 2:", part2(buttons))

