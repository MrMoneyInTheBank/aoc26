from typing import Final

INPUT_FILEPATH: Final[str] = "input.txt"


def read() -> list[list[str]]:
    use_sample: str = input("Use sample (y/n): ")
    grid: list[list[str]] = []

    if use_sample == "n":
        with open(INPUT_FILEPATH, "r") as file:
            for line in file:
                grid.append(list(line.strip()))
    else:
        print("Paste sample (press Enter twice when done):\n")
        while True:
            line = input().strip()
            if not line:
                break
            grid.append(list(line.strip()))

    return grid


def gen_trace(left: bool, right: bool, top: bool, bottom: bool) -> str:
    if left and right:
        return "-"
    elif left and top:
        return "J"
    elif left and bottom:
        return "7"
    elif right and top:
        return "L"
    elif right and bottom:
        return "F"
    elif top and bottom:
        return "|"
    else:
        raise RuntimeError("Get fucked")


def solve(grid: list[list[str]]) -> int:
    ROWS: int = len(grid)
    COLS: int = len(grid[0])
    DIRS: list[tuple[tuple[int, int], str]] = [
        ((0, -1), "-FL"),
        ((0, 1), "-7J"),
        ((-1, 0), "|F7"),
        ((1, 0), "|LJ"),
    ]
    search: list[tuple[int, int]] = [
        (row, col)
        for row in range(len(grid))
        for col in range(len(grid[0]))
        if grid[row][col] == "."
    ]

    def place(row: int, col: int) -> bool:  # True: placed, False: didn't place
        certain: list[bool] = [False] * 4
        possible: list[bool] = [False] * 4

        for idx, ((dr, dc), pointing) in enumerate(DIRS):
            r, c = row + dr, col + dc

            if not (0 <= r < ROWS and 0 <= c < COLS):
                continue

            trace = grid[r][c]
            if trace in pointing:
                certain[idx] = possible[idx] = True
            elif trace == ".":
                possible[idx] = True

        if sum(certain) == 2:
            chosen = certain
        elif sum(possible) == 2:
            chosen = possible
        else:
            return False

        grid[row][col] = gen_trace(*chosen)
        return True

    while search:
        row, col = search.pop()
        if grid[row][col] != ".":
            continue

        if place(row, col):
            for (dr, dc), _ in DIRS:
                r, c = row + dr, col + dc

                if 0 <= r < ROWS and 0 <= c < COLS and grid[r][c] == ".":
                    search.append((r, c))
        else:
            continue

    TRACE_TO_TIME: dict[str, int] = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
        "#": 0,
        ".": 0,
    }
    time: int = 0

    for row in range(ROWS):
        for col in range(COLS):
            time += TRACE_TO_TIME[grid[row][col]] * (1 + row + 1000 * col)

    return time


def main() -> None:
    print(f"Time taken: {solve(read())}")


if __name__ == "__main__":
    main()
