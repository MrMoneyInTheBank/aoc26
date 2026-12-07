import math
from typing import Literal
from itertools import product
from collections import defaultdict, deque

LIGHT_ONE: tuple[int, int] = 47, 30
LIGHT_TWO: tuple[int, int] = 29, 59
LIGHT_THREE: tuple[int, int] = 56, 35

type SymmetryType = tuple[bool, Literal[1, -1], Literal[1, -1]]


def read(filepath: str) -> defaultdict[int, list[int]]:
    graph: defaultdict[int, list[int]] = defaultdict(list)
    with open(filepath, "r") as file:
        for line in file:
            parent, children = line.split("-")
            node: int = int(parent)
            adj_list: list[int] = list(map(int, children.split(",")))

            for child in adj_list:
                graph[node].append(child)
                graph[child].append(node)

    return graph


def bfs(
    q: deque[tuple[int, int]], graph: defaultdict[int, list[int]]
) -> dict[int, int]:
    distances: dict[int, int] = {n: 0 for n, _ in q}

    while q:
        node, dis = q.popleft()

        for child in graph[node]:
            if child in distances and distances[child] <= 1 + dis:
                continue
            else:
                distances[child] = 1 + dis
                q.append((child, distances[child]))

    return distances


def find_corners(graph: defaultdict[int, list[int]]) -> list[int]:
    corners: list[int] = []

    for node, children in graph.items():
        if len(children) == 2:
            corners.append(node)

    return corners


def find_center_node(corners: list[int], graph: defaultdict[int, list[int]]) -> int:

    q: deque[tuple[int, int]] = deque([(c, 0) for c in corners])
    distances: dict[int, int] = bfs(q, graph)

    center, max_distance = corners[0], 0

    for node, distance in distances.items():
        if distance > max_distance:
            center = node
            max_distance = distance

    return center


def find_node_coords(
    corners: list[int], graph: defaultdict[int, list[int]]
) -> dict[int, tuple[int, int]]:
    corner_a: int = corners[0]
    corner_b: int | None = None
    n: int = math.isqrt(len(graph))

    dist_a: dict[int, int] = bfs(q=deque([(corner_a, 0)]), graph=graph)
    for corner in corners:
        if dist_a[corner] == n - 1:
            corner_b = corner
            break

    assert corner_b is not None
    dist_b: dict[int, int] = bfs(q=deque([(corner_b, 0)]), graph=graph)

    coords: dict[int, tuple[int, int]] = {}

    for node, da in dist_a.items():
        db = dist_b[node]

        assert (da + db + 1 - n) % 2 == 0
        y = (da + db + 1 - n) // 2
        x = da - y

        assert 0 <= x < n
        assert 0 <= y < n

        coords[node] = (x, y)

    assert len(set(coords.values())) == len(coords.values())

    return coords


def solve(graph: defaultdict[int, list[int]]) -> tuple[int, tuple[int, int]]:
    corners: list[int] = find_corners(graph)
    center_node: int = find_center_node(corners, graph)
    coords: dict[int, tuple[int, int]] = find_node_coords(corners, graph)

    symmetries: list[SymmetryType] = list(product((False, True), (1, -1), (1, -1)))

    def apply_sym(sym: SymmetryType, pos: tuple[int, int]) -> tuple[int, int]:
        swap, sx, sy = sym
        x, y = pos

        if swap:
            x, y = y, x

        return sx * x, sy * y

    one: tuple[int, int] = coords[1]
    two: tuple[int, int] = coords[2]
    three: tuple[int, int] = coords[3]
    light_2026: tuple[int, int] = coords.get(2026, (0, 0))
    light_2026_final_position = light_2026

    def place(
        sym: SymmetryType, pos: tuple[int, int], shift: tuple[int, int]
    ) -> tuple[int, int]:
        x, y = apply_sym(sym, pos)
        return x + shift[0], y + shift[1]

    for sym in symmetries:
        ox, oy = apply_sym(sym, one)
        shift = (LIGHT_ONE[0] - ox, LIGHT_ONE[1] - oy)

        if (
            place(sym, two, shift) == LIGHT_TWO
            and place(sym, three, shift) == LIGHT_THREE
        ):
            light_2026_final_position = place(sym, light_2026, shift)
            break

    return center_node, light_2026_final_position


def main() -> None:
    print(solve(read(input("Enter (sample/input): ") + ".txt")))


if __name__ == "__main__":
    main()
