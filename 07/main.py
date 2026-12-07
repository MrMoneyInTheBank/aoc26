from typing import Literal
from dataclasses import dataclass
from sympy import Matrix


@dataclass(frozen=True)
class AbsolutePosition:
    name: str
    offset: tuple[int, int]


@dataclass(frozen=True)
class RelativePosition:
    name: str
    source: str
    offset: tuple[int, int]


@dataclass(frozen=True)
class BetweenPosition:
    name: str
    sources: tuple[str, str]


type Position = AbsolutePosition | RelativePosition | BetweenPosition


def parse_offset(token: str) -> tuple[int, int]:
    x, y = map(int, token.split(","))
    return x, y


def read(filename: str) -> tuple[list[Position], list[str]]:
    positions: list[Position] = []

    with open(f"{filename}.txt") as file:
        for line in file:
            tokens = line.split()

            if not tokens:
                continue

            name = tokens[0]

            if len(tokens) == 4:
                positions.append(
                    AbsolutePosition(
                        name=name,
                        offset=parse_offset(tokens[-1]),
                    )
                )

            elif tokens[2] == "between":
                positions.append(
                    BetweenPosition(
                        name=name,
                        sources=(tokens[3], tokens[5]),
                    )
                )

            else:
                positions.append(
                    RelativePosition(
                        name=name,
                        source=tokens[-1],
                        offset=parse_offset(tokens[2]),
                    )
                )

    labels: set[str] = set()

    for pos in positions:
        labels.add(pos.name)

        match pos:
            case RelativePosition(source=source):
                labels.add(source)

            case BetweenPosition(sources=(s1, s2)):
                labels.update((s1, s2))

    return positions, sorted(labels)


def solve_axis(
    positions: list[Position],
    labels: list[str],
    target: str,
    axis: Literal[0, 1],
) -> int:
    col_map = {label: i for i, label in enumerate(labels)}
    num_vars = len(labels)
    rows: list[list[int]] = []

    for pos in positions:
        row = [0] * (num_vars + 1)

        match pos:
            case AbsolutePosition(name, offset):
                row[col_map[name]] = 1
                row[-1] = offset[axis]

            case RelativePosition(name, source, offset):
                row[col_map[name]] = 1
                row[col_map[source]] = -1
                row[-1] = offset[axis]

            case BetweenPosition(name, (s1, s2)):
                row[col_map[name]] = 2
                row[col_map[s1]] = -1
                row[col_map[s2]] = -1

        rows.append(row)

    reduced, pivots = Matrix(rows).rref()
    pivot_row = pivots.index(col_map[target])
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
