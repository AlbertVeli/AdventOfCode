#!/usr/bin/env python3

import sys
try:
    import networkx as nx
except ImportError:
    sys.exit("Install NetworkX with: pip install networkx")

def parse_graph(lines):
    # Each row lists wires from one light to its neighbors in either direction.
    graph = nx.Graph()
    for line in lines:
        line = line.strip()
        if not line:
            continue

        source, neighbors = line.split("-", 1)
        light = int(source)
        graph.add_node(light)
        if neighbors.strip():
            graph.add_edges_from((light, int(neighbor)) for neighbor in neighbors.split(","))

    return graph

def oriented_targets(graph, corners, anchors, target_light):
    # Distances from two adjacent corners recover coordinates along both axes.
    origin = nx.single_source_shortest_path_length(graph, corners[0])
    adjacent = min(corners[1:], key=origin.__getitem__)
    side = origin[adjacent]
    other = nx.single_source_shortest_path_length(graph, adjacent)
    relative = {}
    for light in list(anchors) + [target_light]:
        # Moving toward the adjacent corner increases one distance and decreases the other.
        x = (origin[light] - other[light] + side) // 2
        relative[light] = (x, origin[light] - x)

    # Swapping axes and changing their signs covers all eight grid orientations.
    for first, second in [(0, 1), (1, 0)]:
        for x_sign in (-1, 1):
            for y_sign in (-1, 1):
                # Translate the transformed coordinates so light 1 lands on its anchor.
                positions = {
                    light: (
                        anchors[1][0] + x_sign * (point[first] - relative[1][first]),
                        anchors[1][1] + y_sign * (point[second] - relative[1][second]),
                    )
                    for light, point in relative.items()
                }
                if all(positions[light] == point for light, point in anchors.items()):
                    # Hand this match to the caller, then resume with the next orientation.
                    yield positions[target_light]

# main
inp = sys.argv[1]
with open(inp) as f:
    lines = f.read().splitlines()
graph = parse_graph(lines)

# part 1, find middle node

# Start from every corner. A one-light grid has degree zero.
corners = [node for node, degree in graph.degree if degree <= 2]
for layer in nx.bfs_layers(graph, corners):
    last_layer = layer

# The center is the only light in the final layer of an odd square grid.
print("Part 1: %s" % last_layer[0])

# part 2, find coordinates of specific node, with rotation/flipping

# The example uses zero-based coordinates from the top left of the printed grid.
if inp == "example.txt":
    target_light = 7
    anchors = {1: (0, 1), 2: (2, 0), 3: (0, 2)}
else:
    target_light = 2026
    anchors = {1: (47, 30), 2: (29, 59), 3: (56, 35)}

if target_light in graph:
    # Shortest paths in the grid give Manhattan distances to the anchors.
    distances = nx.single_source_shortest_path_length(graph, target_light)

    # The distance to light 1 bounds the search along both axes.
    anchor_x, anchor_y = anchors[1]
    radius = distances[1]
    candidates = set()
    for x in range(anchor_x - radius, anchor_x + radius + 1):
        for y in range(anchor_y - radius, anchor_y + radius + 1):
            if all(
                abs(x - ax) + abs(y - ay) == distances[light]
                for light, (ax, ay) in anchors.items()
            ):
                candidates.add((x, y))

    if len(candidates) > 1:
        # Distances alone can tie. Keep positions consistent with the grid and anchors.
        candidates.intersection_update(oriented_targets(graph, corners, anchors, target_light))

    for x, y in sorted(candidates):
        print("Part 2: %s,%s" % (x, y))
