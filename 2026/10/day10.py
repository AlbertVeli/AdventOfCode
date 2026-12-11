#!/usr/bin/env python3

import sys
from math import prod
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

with open(sys.argv[1]) as f:
    regions = f.read().strip().split("\n\n")

print(prod(solve_region(region) for region in regions))
