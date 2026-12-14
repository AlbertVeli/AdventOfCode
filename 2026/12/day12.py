#!/usr/bin/env python3
"""Find the shortest crossing without building the entire workshop.

Each position is a (row, column) pair. The graph is a dictionary of
dictionaries, where graph[start][end] is the number of steps between
two connected positions.

Initially each connection is a single step between floor cells. After
compression, one connection represents a whole path between doorways.
"""

import re
import sys
from heapq import heappop, heappush
from math import inf
from pathlib import Path


def parse(data):
    """Read the two diagrams belonging to each room name."""
    rooms = {}
    pattern = r'Room "(.)":\s*\n([\s\S]+?)\n\n([.#\n]+)'

    for name, recursive_grid, mundane_grid in re.findall(pattern, data.strip()):
        rooms[name] = {
            "recursive": recursive_grid.strip().splitlines(),
            "mundane": mundane_grid.strip().splitlines(),
        }

    return rooms


def distances(graph, start):
    """Use Dijkstra's algorithm to find distances from one starting position."""
    best = {start: 0}
    queue = [(0, start)]

    while queue:
        # The heap gives us the shortest remaining path first.
        steps, position = heappop(queue)

        # A shorter path may have been found since we queued this one.
        if steps > best[position]:
            continue

        for neighbor, distance in graph[position].items():
            new_steps = steps + distance
            previous_steps = best.get(neighbor, inf)

            if new_steps < previous_steps:
                best[neighbor] = new_steps
                heappush(queue, (new_steps, neighbor))

    return best


def compress(graph, size):
    """Replace the room's interior with shortest paths between its doors."""
    # A recursive room can have several doors on each side.
    doors = set()
    last = size - 1

    for row, column in graph:
        if row == 0 or row == last or column == 0 or column == last:
            doors.add((row, column))

    # From outside the room, all we need to know is where we can
    # come out again and how many steps it takes to get there.
    compressed = {}

    for entrance in doors:
        reachable = distances(graph, entrance)
        exits = {}

        for position, steps in reachable.items():
            if position in doors and position != entrance:
                exits[position] = steps

        # If the only way out is back through the same door, entering
        # this room would just add a detour to the path.
        if exits:
            compressed[entrance] = exits

    return compressed


def join_tiles(graph, tile_size):
    """Connect matching openings on the borders of neighboring tiles."""
    # Check only down and right because we add both directions at once.
    # For tiles of size 5, the bottom rows are 4, 9, 14, and so on.
    for position in graph:
        row, column = position

        if (row + 1) % tile_size == 0:
            below = (row + 1, column)
            if below in graph:
                graph[position][below] = 1
                graph[below][position] = 1

        if (column + 1) % tile_size == 0:
            right = (row, column + 1)
            if right in graph:
                graph[position][right] = 1
                graph[right][position] = 1


def mundane(grid):
    """Build a room directly from its walls and floor cells."""
    graph = {}

    for row, line in enumerate(grid):
        for column, cell in enumerate(line):
            if cell == ".":
                graph[row, column] = {}

    # Each floor cell is a tile of width one, so this connects all
    # pairs of horizontally or vertically adjacent floor cells.
    join_tiles(graph, tile_size=1)
    return compress(graph, len(grid))


def place_room(graph, room, top, left):
    """Copy one room into the larger grid, shifting both ends of each path."""
    for entrance, exits in room.items():
        row, column = entrance
        new_entrance = (top + row, left + column)
        graph[new_entrance] = {}

        for destination, steps in exits.items():
            end_row, end_column = destination
            new_destination = (top + end_row, left + end_column)
            graph[new_entrance][new_destination] = steps


def recursive(grid, children, tile_size):
    """Build a larger room using the compressed rooms from the previous level."""
    graph = {}

    for tile_row, line in enumerate(grid):
        for tile_column, name in enumerate(line):
            # For example, a 5x5 tile at (1, 2) starts at cell (5, 10).
            top = tile_row * tile_size
            left = tile_column * tile_size
            place_room(graph, children[name], top, left)

    # So far each tile only has paths inside itself. Add the single
    # steps between tiles before looking for paths across the whole room.
    join_tiles(graph, tile_size)
    size = len(grid) * tile_size
    return compress(graph, size)


def solve(rooms, expansions=8):
    # Work from the smallest rooms outward. All rooms at a given
    # level have the same side length, measured in floor cells.
    size = len(rooms["T"]["mundane"])
    paths = {}

    for name, room in rooms.items():
        paths[name] = mundane(room["mundane"])

    # Even with zero expansions, T starts as a grid of mundane rooms.
    # That initial grid accounts for the extra level.
    for _ in range(expansions + 1):
        next_paths = {}

        # Build each room type once, however often it appears in the grid.
        # Keep the previous level intact until every new room is ready.
        for name, room in rooms.items():
            next_paths[name] = recursive(room["recursive"], paths, size)

        paths = next_paths
        size *= len(rooms["T"]["recursive"])

    # We can start at any left door and finish at any right door.
    shortest = inf
    workshop = paths["T"]

    for entrance, exits in workshop.items():
        _, start_column = entrance
        if start_column != 0:
            continue

        for destination, steps in exits.items():
            _, end_column = destination
            if end_column == size - 1:
                shortest = min(shortest, steps)

    if shortest == inf:
        raise ValueError("No path crosses the workshop")

    return shortest


if __name__ == "__main__":
    data = Path(sys.argv[1]).read_text()
    rooms = parse(data)
    print(solve(rooms))
