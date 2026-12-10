import sys
import threading
from typing import Final

INPUT_FILEPATH: Final[str] = "input.txt"

DELTA: Final[dict[str, tuple[int, int]]] = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1),
}
CONNECTS: Final[dict[str, str]] = {
    "|": "UD",
    "-": "LR",
    "F": "DR",
    "7": "DL",
    "L": "UR",
    "J": "UL",
}
SHAPE: Final[dict[frozenset[str], str]] = {frozenset(v): k for k, v in CONNECTS.items()}
TRACE_TO_TIME: Final[dict[str, int]] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def read() -> list[list[str]]:
    use_sample: str = input("Use sample (y/n): ")
    grid: list[list[str]] = []
    if use_sample == "n":
        with open(INPUT_FILEPATH, "r") as file:
            for line in file:
                line = line.strip()
                if line:
                    grid.append(list(line))
    else:
        print("Paste sample (press Enter twice when done):\n")
        while True:
            line = input().strip()
            if not line:
                break
            grid.append(list(line))
    return grid


class State:
    __slots__ = ("e", "deg", "other", "total")

    def __init__(self, n_edges: int, n_tiles: int) -> None:
        self.e: list[int] = [-1] * n_edges
        self.deg: list[int] = [0] * n_tiles
        self.other: list[int] = list(range(n_tiles))
        self.total: int = 0

    def copy(self) -> "State":
        s = State.__new__(State)
        s.e = self.e[:]
        s.deg = self.deg[:]
        s.other = self.other[:]
        s.total = self.total
        return s


def solve(grid: list[list[str]]) -> int:
    R, C = len(grid), len(grid[0])
    N = sum(ch != "#" for row in grid for ch in row)

    # tile id = r * C + c. Edge ids: 2*t = edge t--(t+1), 2*t+1 = edge t--(t+C)
    ends: list[tuple[int, int] | None] = [None] * (2 * R * C)
    adj: list[list[tuple[int, int, str]]] = [[] for _ in range(R * C)]
    edge_ids: list[int] = []

    for r in range(R):
        for c in range(C):
            if grid[r][c] == "#":
                continue
            t = r * C + c
            for d, (dr, dc) in DELTA.items():
                nr, nc = r + dr, c + dc
                if not (0 <= nr < R and 0 <= nc < C) or grid[nr][nc] == "#":
                    continue
                nb = nr * C + nc
                if d == "R":
                    eid = 2 * t
                elif d == "L":
                    eid = 2 * nb
                elif d == "D":
                    eid = 2 * t + 1
                else:
                    eid = 2 * nb + 1
                adj[t].append((eid, nb, d))
                if ends[eid] is None:
                    ends[eid] = (min(t, nb), max(t, nb))
                    edge_ids.append(eid)
    edge_ids.sort()

    def set_edge(s: State, eid: int, val: int, dirty: list[int]) -> bool:
        cur = s.e[eid]
        if cur == val:
            return True
        if cur != -1:
            return False
        s.e[eid] = val
        a, b = ends[eid]  # type: ignore[misc]
        dirty.append(a)
        dirty.append(b)
        if val == 0:
            return True
        s.deg[a] += 1
        s.deg[b] += 1
        if s.deg[a] > 2 or s.deg[b] > 2:
            return False
        s.total += 1
        ea, eb = s.other[a], s.other[b]
        if ea == b:
            return s.total == N
        s.other[ea] = eb
        s.other[eb] = ea
        return True

    def propagate(s: State, dirty: list[int]) -> bool:
        while dirty:
            t = dirty.pop()
            used = s.deg[t]
            unk = [eid for eid, _, _ in adj[t] if s.e[eid] == -1]
            if used > 2 or used + len(unk) < 2:
                return False
            if not unk:
                continue
            if used == 2:
                val = 0
            elif used + len(unk) == 2:
                val = 1
            else:
                continue
            for eid in unk:
                if not set_edge(s, eid, val, dirty):
                    return False
        return True

    def search(s: State) -> State | None:
        pick = next((eid for eid in edge_ids if s.e[eid] == -1), None)
        if pick is None:
            return s
        for val in (1, 0):
            n = s.copy()
            dirty: list[int] = []
            if set_edge(n, pick, val, dirty) and propagate(n, dirty):
                res = search(n)
                if res is not None:
                    return res
        return None

    state = State(2 * R * C, R * C)
    dirty: list[int] = []
    for r in range(R):
        for c in range(C):
            ch = grid[r][c]
            if ch in CONNECTS:
                t = r * C + c
                sides = [(eid, d in CONNECTS[ch]) for eid, _, d in adj[t]]
                if sum(w for _, w in sides) != 2:
                    raise RuntimeError(f"trace at {r},{c} points at a wall")
                for eid, wanted in sides:
                    if not set_edge(state, eid, 1 if wanted else 0, dirty):
                        raise RuntimeError("input contradicts itself")
    dirty.extend(r * C + c for r in range(R) for c in range(C) if grid[r][c] != "#")
    if not propagate(state, dirty):
        raise RuntimeError("no valid board")

    result = search(state)
    if result is None:
        raise RuntimeError("no valid board")

    time = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] == "#":
                continue
            t = r * C + c
            dirs = frozenset(d for eid, _, d in adj[t] if result.e[eid] == 1)
            grid[r][c] = SHAPE[dirs]
            time += TRACE_TO_TIME[grid[r][c]] * (1 + r + 1000 * c)
    return time


def main() -> None:
    print(f"Time taken: {solve(read())}")


if __name__ == "__main__":
    sys.setrecursionlimit(1_000_000)
    threading.stack_size(512 * 1024 * 1024)
    t = threading.Thread(target=main)
    t.start()
    t.join()
