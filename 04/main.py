import sys
from typing import Final, Optional

SAMPLE_FILEPATH: Final[str] = "sample.txt"
INPUT_FILEPATH: Final[str] = "input.txt"


def read(sample: str) -> list[str]:
    filepath: str = SAMPLE_FILEPATH if sample != "" else INPUT_FILEPATH
    barcodes: list[str] = []

    with open(filepath, "r") as file:
        for line in file.readlines():
            barcodes.append(line.strip())

    return barcodes


def count_instructions(barcode: str) -> int:
    for period in range(1, len(barcode) + 1):
        groups: list[Optional[str]] = [None] * period
        valid: bool = True

        for idx, char in enumerate(barcode):
            if char == "?":
                continue
            group = idx % period
            if groups[group] is None:
                groups[group] = char
            elif groups[group] != char:
                valid = False
                break

        if valid:
            return period
    return len(barcode)


def solve(barcodes: list[str]) -> tuple[int, int]:
    ### PART 1
    sum_instructions: int = sum(count_instructions(barcode) for barcode in barcodes)

    ### PART 2
    single_instructions: int = count_instructions(
        "".join(("".join(barcode) for barcode in barcodes))
    )

    return sum_instructions, single_instructions


def main(sample: str) -> None:
    print(solve(read(sample)))


if __name__ == "__main__":
    flag: str = ""
    if len(sys.argv) == 2:
        flag = sys.argv[1]
    elif len(sys.argv) > 2:
        sys.exit("Enter a single flag to use sample input")

    main(flag)
