from typing import Literal
from dataclasses import dataclass
from sympy import Matrix


@dataclass
class Position:
    name: str
    position_type: Literal["Absolute"] | Literal["Relative"]
    offset: tuple[int, int] | None
    source: str | None
    between: tuple[str, str] | None


def read(filename: str) -> tuple[list[Position], list[str]]:
    positions: list[Position] = []
    labels: set[str] = set()

    with open(filename + ".txt", "r") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            tokens: list[str] = line.split(" ")
            labels.add(tokens[0])

            if len(tokens) == 4:
                x, y = list(map(int, tokens[-1].split(",")))
                positions.append(
                    Position(
                        name=tokens[0],
                        position_type="Absolute",
                        offset=(x, y),
                        source=None,
                        between=None,
                    )
                )
            elif tokens[2] == "between":
                labels.update([tokens[3], tokens[5]])
                positions.append(
                    Position(
                        name=tokens[0],
                        position_type="Relative",
                        offset=None,
                        source=None,
                        between=(tokens[3], tokens[5]),
                    )
                )
            else:
                x, y = list(map(int, tokens[2].split(",")))
                labels.add(tokens[-1])
                positions.append(
                    Position(
                        name=tokens[0],
                        position_type="Relative",
                        offset=(x, y),
                        source=tokens[-1],
                        between=None,
                    )
                )

    return positions, sorted(labels)


def solve_axis(
    positions: list[Position],
    labels: list[str],
    target: str,
    axis: Literal[0, 1],
) -> int:
    col_map: dict[str, int] = {label: i for i, label in enumerate(labels)}
    num_vars: int = len(labels)
    rows: list[list[int]] = []

    for pos in positions:
        row: list[int] = [0] * (num_vars + 1)

        if pos.position_type == "Absolute":
            assert pos.offset is not None
            row[col_map[pos.name]] = 1
            row[-1] = pos.offset[axis]
        elif pos.between is not None:
            s1, s2 = pos.between
            row[col_map[pos.name]] = 2
            row[col_map[s1]] = -1
            row[col_map[s2]] = -1
        else:
            assert pos.source is not None
            assert pos.offset is not None
            row[col_map[pos.name]] = 1
            row[col_map[pos.source]] = -1
            row[-1] = pos.offset[axis]

        rows.append(row)

    reduced, pivots = Matrix(rows).rref()
    target_col: int = col_map[target]
    pivot_row: int = pivots.index(target_col)
    return int(reduced[pivot_row, -1])


def solve(positions: list[Position], labels: list[str], target: str) -> tuple[int, int]:
    x: int = solve_axis(positions, labels, target, 0)
    y: int = solve_axis(positions, labels, target, 1)
    return (x, y)


def main() -> None:
    positions1, labels1 = read(input("Enter part 1 file: "))
    print(solve(positions1, labels1, "SHOVEL"))

    positions2, labels2 = read(input("Enter part 2 file: "))
    print(solve(positions2, labels2, "X"))


if __name__ == "__main__":
    main()
