import sys
from collections import Counter
from pathlib import Path
from typing import Final
from functools import reduce

FILEPATH: Final[Path] = Path("input.txt")


def read(path: Path) -> list[int]:
    with open(path, "r") as f:
        return [int(line) for line in f if line.strip()]


def solve(path: Path, rev: bool) -> int:
    input: list[int] = read(path)
    freq: list[tuple[int, int]] = sorted(
        [(f, key) for key, f in Counter(input).items()],
        key=lambda pair: pair[0],
        reverse=rev,
    )[:3]
    print(freq)

    return reduce(lambda acc, curr: acc * curr, [p[1] for p in freq], 1)


def main() -> None:
    if len(sys.argv) == 2:
        if input(f"Override input file with {sys.argv[1]}? y/N: ") == "y":
            print(solve(Path(sys.argv[1]), rev=True))
            print(solve(Path(sys.argv[1]), rev=False))
    elif len(sys.argv) > 2:
        raise RuntimeError("Invalid flags")
    else:
        print(solve(FILEPATH, rev=True))
        print(solve(FILEPATH, rev=False))


if __name__ == "__main__":
    main()
