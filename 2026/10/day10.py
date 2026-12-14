#!/usr/bin/env python3

import sys
from heapq import heappop, heappush
from math import inf, prod
try:
    import networkx as nx
except ImportError:
    sys.exit("Install NetworkX with: pip install networkx")

def parse_region(region):
    graph = nx.Graph()
    robots = []
    shelters = set()

    for y, row in enumerate(region.splitlines()):
        for x, tile in enumerate(row):
            if tile == "#":
                continue

            pos = (x, y)
            graph.add_node(pos)

            if tile == "@":
                robots.append(pos)
            elif tile == "S":
                shelters.add(pos)

            # Connect previously visited adjacent nodes.
            for neighbor in [(x-1, y), (x, y-1)]:
                if neighbor in graph:
                    graph.add_edge(pos, neighbor)

    return graph, robots, shelters

def solve_region(region):
    graph, robots, shelters = parse_region(region)

    # Compute shortest distances from the nearest shelter.
    distances = nx.multi_source_dijkstra_path_length(graph, shelters)
    return sum(distances[robot] for robot in robots)


def build_moves(graph):
    """Look up the result of each broadcast at every floor or shelter."""
    directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
    moves = []

    for dx, dy in directions:
        destinations = {}
        for x, y in graph:
            neighbor = (x + dx, y + dy)
            if neighbor in graph:
                destinations[x, y] = neighbor
            else:
                destinations[x, y] = (x, y)
        moves.append(destinations)

    return moves


def lower_bound(state, distances):
    # Even if every broadcast helps, the farthest robot still needs
    # at least this many instructions to get home.
    return max(distances[position] for position in state)


def solve_broadcast(region):
    graph, robots, shelters = parse_region(region)
    moves = build_moves(graph)
    distances = nx.multi_source_dijkstra_path_length(graph, shelters)

    # Each robot has its own maze. Keep them in the same order throughout
    # the search so that a tuple identifies the whole group's position.
    start = tuple(robots)
    best = {start: 0}
    queue = [(lower_bound(start, distances), 0, start)]

    while queue:
        estimate, sent, state = heappop(queue)
        if sent > best[state]:
            continue

        # The estimate equals the number sent when every robot has
        # distance zero. A* guarantees this is the shortest solution.
        if estimate == sent:
            return sent

        for destinations in moves:
            # Robots in shelters also obey the broadcast and may leave.
            positions = []
            for position in state:
                positions.append(destinations[position])
            next_state = tuple(positions)

            next_sent = sent + 1
            if next_sent >= best.get(next_state, inf):
                continue

            best[next_state] = next_sent
            remaining = lower_bound(next_state, distances)
            heappush(queue, (next_sent + remaining, next_sent, next_state))

    raise ValueError("No broadcast sequence reaches all shelters")


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        regions = f.read().strip().split("\n\n")

    print(prod(solve_region(region) for region in regions))
    print(prod(solve_broadcast(region) for region in regions))
