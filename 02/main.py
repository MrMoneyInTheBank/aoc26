from typing import Final

ORDER: str = "roygbv"
IDX_MAP: Final[dict[str, int]] = {char: idx for idx, char in enumerate(ORDER)}


def read() -> str:
    return input("Paste puzzle input: ")


def solve(path: str) -> tuple[int, int]:
    freq: dict[str, int] = {}

    distance: int = 0
    current_waypoint: str = "r"

    for waypoint in path:
        if waypoint not in freq:
            freq[waypoint] = 0
        freq[waypoint] += 1

        dest_idx: int = IDX_MAP[waypoint]
        curr_idx: int = IDX_MAP[current_waypoint]

        if dest_idx > curr_idx:
            distance += dest_idx - curr_idx
        else:
            distance += 6 - curr_idx + dest_idx

        current_waypoint = waypoint

    max_distance: int = 0
    current_waypoint = "r"

    for _ in range(len(path)):
        if current_waypoint in freq:
            max_distance += 6
            freq[current_waypoint] -= 1

            if freq[current_waypoint] == 0:
                del freq[current_waypoint]
        else:
            idx: int = IDX_MAP[current_waypoint]

            jump: int = 0
            next_waypoint = ""

            for jdx in range(idx - 1, -1, -1):
                if ORDER[jdx] in freq:
                    next_waypoint = ORDER[jdx]
                    jump = 6 - idx + IDX_MAP[ORDER[jdx]]

                    break

            for jdx in range(5, idx, -1):
                if ORDER[jdx] in freq:
                    bounce = IDX_MAP[ORDER[jdx]] - idx

                    if bounce > jump:
                        jump = bounce
                        next_waypoint = ORDER[jdx]

                    break

            max_distance += jump
            freq[next_waypoint] -= 1
            if freq[next_waypoint] == 0:
                del freq[next_waypoint]

            current_waypoint = next_waypoint

    return distance, max_distance


def main() -> None:
    try:
        while True:
            print(solve(read()))
    except KeyboardInterrupt:
        print("\nBye bye.")


if __name__ == "__main__":
    main()
