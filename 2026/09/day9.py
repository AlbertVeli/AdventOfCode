#!/usr/bin/env python3

import sys

# Pure python solution, no magical imports, sys is only used to read argv.

# Direction vectors as (dx, dy); y grows downward, so north is -1.
N = (0, -1)
S = (0, 1)
W = (-1, 0)
E = (1, 0)

# Which directions each trace shape connects to.
connections = {
    "|": {N, S},
    "-": {W, E},
    "F": {S, E},
    "7": {S, W},
    "L": {N, E},
    "J": {N, W},
    # obstruction, no connections
    "#": set(),
}

# Base print time per trace shape (obstructions are never printed).
print_times = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
# Reverse of each direction: a neighbor to the east must connect west to link to us.
opposite = {N: S, S: N, W: E, E: W}

def candidates_for(board, x, y):
    """Return the shapes that fit the '.' tile at (x, y) given its neighbors.

    A direction is required if a neighbor trace points at us, and forbidden if
    it is off the board, an obstruction, or a trace not pointing at us.
    Unknown ('.') neighbors give no information yet.
    """
    required = set()
    forbidden = set()
    for direction, reverse in opposite.items():
        dx, dy = direction
        nx, ny = x + dx, y + dy
        # Off the board: cannot connect outward.
        if not (0 <= ny < len(board) and 0 <= nx < len(board[ny])):
            forbidden.add(direction)
            continue

        neighbor = board[ny][nx]
        if neighbor == ".":
            continue
        # Neighbor connects toward us -> we must connect to it;
        # otherwise (including obstructions) we must not.
        if reverse in connections[neighbor]:
            required.add(direction)
        else:
            forbidden.add(direction)

    # Shapes containing all required and no forbidden directions.
    return [
        shape
        for shape in print_times
        if required <= connections[shape]
        and forbidden.isdisjoint(connections[shape])
    ]


def repair(board):
    """Deduce damaged '.' tiles in place by constraint propagation.

    If exactly one shape fits a '.', fill it in. Repeat until a full pass
    changes nothing, since each fill can unlock deductions for its neighbors.
    Raises ValueError if some tile has no valid shape.
    """
    while True:
        changed = False
        for y, row in enumerate(board):
            for x, tile in enumerate(row):
                # Only damaged tiles need deducing.
                if tile != ".":
                    continue

                candidates = candidates_for(board, x, y)
                # Contradictory constraints: the board is invalid.
                if not candidates:
                    raise ValueError("No valid trace at x=%d, y=%d" % (x, y))
                # Unique fit -> deduced; ambiguous tiles stay '.' for now.
                if len(candidates) == 1:
                    row[x] = candidates[0]
                    changed = True
        # Fixed point: nothing more can be deduced.
        if not changed:
            return

def check_loops(board):
    """Return False if the board can no longer form a single closed loop.

    Fails if a placed trace connects to the edge or to a tile that doesn't
    connect back, or if a closed loop exists that doesn't cover every
    non-obstruction tile (i.e. there would be more than one circuit).
    """
    wanted = sum(1 for row in board for tile in row if tile != "#")

    # Every placed trace must be consistent with its already-placed neighbors.
    for y, row in enumerate(board):
        for x, tile in enumerate(row):
            if tile not in print_times:
                continue
            for dx, dy in connections[tile]:
                nx, ny = x + dx, y + dy
                if not (0 <= ny < len(board) and 0 <= nx < len(board[ny])):
                    return False
                neighbor = board[ny][nx]
                if neighbor == ".":
                    continue
                if (-dx, -dy) not in connections[neighbor]:
                    return False

    # Group linked traces into components; a component with no link to an
    # unknown '.' tile is a closed loop, which must contain every tile.
    seen = set()
    for y, row in enumerate(board):
        for x, tile in enumerate(row):
            if tile not in print_times or (x, y) in seen:
                continue
            seen.add((x, y))
            stack = [(x, y)]
            size = 0
            closed = True
            while stack:
                cx, cy = stack.pop()
                size += 1
                for dx, dy in connections[board[cy][cx]]:
                    nx, ny = cx + dx, cy + dy
                    if board[ny][nx] == ".":
                        closed = False
                    elif (nx, ny) not in seen:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            if closed and size != wanted:
                return False
    return True

def solve(board):
    """Complete the board into one single loop via recursive backtracking.

    Returns a fully repaired board, or None if this branch is a dead end.
    The input board is never modified.
    """
    # Work on a copy so sibling branches don't see each other's guesses.
    board = [row[:] for row in board]
    try:
        repair(board)
    except ValueError:
        return None
    # Contradiction or multiple circuits: prune the whole branch.
    if not check_loops(board):
        return None

    # Pick the '.' tile with the fewest candidates (fails fastest).
    best = None
    for y, row in enumerate(board):
        for x, tile in enumerate(row):
            if tile != ".":
                continue
            candidates = candidates_for(board, x, y)
            if best is None or len(candidates) < len(best[2]):
                best = (x, y, candidates)

    # Nothing left to guess; check_loops guarantees a single closed loop.
    if best is None:
        return board

    x, y, candidates = best
    for shape in candidates:
        board[y][x] = shape
        result = solve(board)
        if result is not None:
            return result
    return None


def print_time(board):
    # Total = base time * position factor (1 + row + 1000 * column) over all
    # known traces; leftover '.' and '#' tiles are skipped.
    total = 0
    for y, row in enumerate(board):
        for x, tile in enumerate(row):
            if tile in print_times:
                total += print_times[tile] * (1 + y + 1000 * x)
    return total


def print_board(board):
    # One line per row, using the plain ASCII tile characters.
    for row in board:
        print("".join(row))


# --- main ---

# board = 2d-"array", addressable like this: board[y][x]
with open(sys.argv[1]) as f:
    board = f.read().splitlines()
board = [list(row) for row in board]

# Part 1: deduce only what is forced.
part1 = [row[:] for row in board]
repair(part1)
print_board(part1)
print("Part 1:", print_time(part1))
print("")

# Part 2: start from the Part 1 deductions and complete every tile into a
# single closed loop.
sys.setrecursionlimit(100000)
part2 = solve(part1)
print_board(part2)
if part2 is None:
    print("Part 2: no solution")
else:
    print("Part 2:", print_time(part2))
