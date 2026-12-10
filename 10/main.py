import sys
from heapq import heappop, heappush
from itertools import count
from typing import Final, Literal, cast
from collections import deque

type Position = tuple[int, int]
type Node = Literal["."] | Literal["#"] | Literal["@"] | Literal["S"]
type Map = list[Region]

INT_MAX: int = sys.maxsize
DIRECTIONS: Final[tuple[Position, Position, Position, Position]] = (
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1),
)
PATH: Final[str] = "."
CRYSTAL: Final[str] = "#"
ROBOT: Final[str] = "@"
SHELTER: Final[str] = "S"


class Region:
    def __init__(self, grid: list[list[Node]]) -> None:
        self.grid = grid

    def _locations(self, target: Literal["@"] | Literal["S"]) -> list[Position]:
        return [
            (row, col)
            for row, cells in enumerate(self.grid)
            for col, cell in enumerate(cells)
            if cell == target
        ]

    @property
    def shelter_locations(self) -> list[Position]:
        return self._locations("S")

    @property
    def robot_locations(self) -> list[Position]:
        return self._locations("@")

    @property
    def shelter_count(self) -> int:
        return len(self.shelter_locations)

    @property
    def robot_count(self) -> int:
        return len(self.robot_locations)

    def _neighbors(self, pos: Position):
        row, col = pos

        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = row + dr, col + dc

            if (
                0 <= nr < len(self.grid)
                and 0 <= nc < len(self.grid[nr])
                and self.grid[nr][nc] != CRYSTAL
            ):
                yield nr, nc

    def _bfs(self, start: Position) -> dict[Position, int]:
        distances = {start: 0}
        queue = deque([start])

        while queue:
            pos = queue.popleft()

            for neighbor in self._neighbors(pos):
                if neighbor in distances:
                    continue

                distances[neighbor] = distances[pos] + 1
                queue.append(neighbor)

        return distances

    def distance_matrix(self) -> list[list[int]]:
        shelters = self.shelter_locations

        return [
            [self._bfs(robot).get(shelter, INT_MAX) for shelter in shelters]
            for robot in self.robot_locations
        ]

    def hungarian(self) -> int:
        costs = self.distance_matrix()
        n = len(costs)

        if n != len(costs[0]):
            raise ValueError("Number of robots and shelters must match")

        u = [0] * (n + 1)
        v = [0] * (n + 1)
        p = [0] * (n + 1)
        way = [0] * (n + 1)

        for i in range(1, n + 1):
            p[0] = i
            j0 = 0
            minv = [INT_MAX] * (n + 1)
            used = [False] * (n + 1)

            while True:
                used[j0] = True
                i0 = p[j0]
                delta = INT_MAX
                j1 = 0

                for j in range(1, n + 1):
                    if not used[j]:
                        cur = costs[i0 - 1][j - 1] - u[i0] - v[j]

                        if cur < minv[j]:
                            minv[j] = cur
                            way[j] = j0

                        if minv[j] < delta:
                            delta = minv[j]
                            j1 = j

                for j in range(n + 1):
                    if used[j]:
                        u[p[j]] += delta
                        v[j] -= delta
                    else:
                        minv[j] -= delta

                j0 = j1

                if p[j0] == 0:
                    break

            while True:
                j1 = way[j0]
                p[j0] = p[j1]
                j0 = j1

                if j0 == 0:
                    break

        assignment = [0] * n

        for j in range(1, n + 1):
            assignment[p[j] - 1] = j - 1

        total = sum(costs[i][assignment[i]] for i in range(n))

        return total

    def a_star(self) -> int:
        starts = tuple(self.robot_locations)
        shelters = self.shelter_locations

        if len(starts) != len(shelters):
            raise ValueError("Number of robots and shelters must match")

        # Determine the unique reachable shelter for each robot.
        targets: list[Position] = []

        for robot in starts:
            reachable = [shelter for shelter in shelters if shelter in self._bfs(robot)]

            if len(reachable) != 1:
                raise ValueError(f"Expected exactly one reachable shelter for {robot}")

            targets.append(reachable[0])

        if len(set(targets)) != len(targets):
            raise ValueError("Multiple robots share a shelter")

        # Precompute distances from each robot's target shelter.
        distances = [self._bfs(target) for target in targets]

        def heuristic(state: tuple[Position, ...]) -> int:
            return max(dist[pos] for pos, dist in zip(state, distances))

        def neighbors(state: tuple[Position, ...]):
            for dr, dc in DIRECTIONS:
                next_state = tuple(
                    (
                        (nr, nc)
                        if (
                            0 <= nr < len(self.grid)
                            and 0 <= nc < len(self.grid[nr])
                            and self.grid[nr][nc] != CRYSTAL
                        )
                        else (row, col)
                    )
                    for row, col in state
                    for nr, nc in [(row + dr, col + dc)]
                )

                if next_state != state:
                    yield next_state

        goal = tuple(targets)

        # A* search.
        pq = []
        tie_breaker = count()

        heappush(
            pq,
            (heuristic(starts), 0, next(tie_breaker), starts),
        )

        best_cost = {starts: 0}

        while pq:
            _, cost, _, state = heappop(pq)

            if cost != best_cost[state]:
                continue

            if state == goal:
                return cost

            for nxt in neighbors(state):
                new_cost = cost + 1

                if new_cost >= best_cost.get(nxt, INT_MAX):
                    continue

                best_cost[nxt] = new_cost

                priority = new_cost + heuristic(nxt)

                heappush(
                    pq,
                    (priority, new_cost, next(tie_breaker), nxt),
                )

        raise ValueError("No solution found")

    def __str__(self) -> str:
        return "\n".join("".join(row) for row in self.grid)


def parse_node(char: str) -> Node:
    if char not in (PATH, CRYSTAL, ROBOT, SHELTER):
        raise ValueError(f"Invalid node: {char!r}")
    return cast(Node, char)


def read() -> Map:
    res: Map = []

    with open(input("Enter file (sample/input): ") + ".txt", "r") as file:
        grid: list[list[Node]] = []

        for line in file:
            if line == "\n":
                res.append(Region(grid=grid))
                grid = []
            else:
                row: list[Node] = [parse_node(char) for char in line.strip()]
                grid.append(row)
        if grid:
            res.append(Region(grid=grid))

    return res


def solve(field: Map) -> tuple[int, int]:
    prod1: int = 1
    prod2: int = 1
    for region in field:
        prod1 *= region.hungarian()
        prod2 *= region.a_star()

    return prod1, prod2


def main() -> None:
    print(solve(read()))


if __name__ == "__main__":
    main()
