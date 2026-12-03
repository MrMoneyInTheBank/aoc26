import sys
from typing import Final

SAMPLE_FILEPATH: Final[str] = "sample.txt"
INPUT_FILEPATH: Final[str] = "input.txt"
TREE: Final[str] = "#"


def read(sample: str) -> list[list[str]]:
    filepath: str = SAMPLE_FILEPATH if sample != "" else INPUT_FILEPATH
    grid: list[list[str]] = []

    with open(filepath, "r") as file:
        for line in file.readlines():
            grid.append(list(line.strip()))

    return grid


def solve(grid: list[list[str]]) -> tuple[int, int]:
    ### PART 1

    n_rows, n_cols = len(grid), len(grid[0])

    row_trees: list[list[int]] = [
        [c for c in range(n_cols) if grid[r][c] == TREE] for r in range(n_rows)
    ]

    non_rotated_count: int = 0
    for row1 in range(n_rows):
        trees = row_trees[row1]
        for idx in range(len(trees)):
            for jdx in range(idx + 1, len(trees)):
                col1, col2 = trees[idx], trees[jdx]
                length = col2 - col1
                row2 = row1 + length
                if (
                    row2 < n_rows
                    and grid[row2][col1] == TREE
                    and grid[row2][col2] == TREE
                ):
                    non_rotated_count += 1

    ### PART 2

    rotated_count: int = 0
    tree_coords: list[tuple[int, int]] = [
        (row, col)
        for row in range(n_rows)
        for col in range(n_cols)
        if grid[row][col] == TREE
    ]

    for row1, col1 in tree_coords:
        for row2, col2 in tree_coords:
            rise: int = row2 - row1
            run: int = col2 - col1

            if rise == 0 or run == 0:
                continue

            row3, col3 = row1 - run, col1 + rise
            row4, col4 = row2 - run, col2 + rise

            if not (
                0 <= row3 < n_rows
                and 0 <= col3 < n_cols
                and 0 <= row4 < n_rows
                and 0 <= col4 < n_cols
            ):
                continue

            if grid[row3][col3] == TREE and grid[row4][col4] == TREE:
                rotated_count += 1

    return non_rotated_count, rotated_count // 4


def main(sample: str) -> None:
    non_rotated_count, rotated_count = solve(read(sample))
    print(
        f"Non-rotated count: {non_rotated_count}\nRotated count: {rotated_count}\nTotal: {non_rotated_count + rotated_count}"
    )


if __name__ == "__main__":
    flag: str = ""
    if len(sys.argv) == 2:
        flag = sys.argv[1]
    elif len(sys.argv) > 2:
        sys.exit("Enter a single flag to use sample input")

    main(flag)
