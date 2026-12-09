from math import isqrt


def read() -> tuple[list[str], int, int]:
    with open(input("Enter a filename (sample/input): ") + ".txt", "r") as file:
        seed: list[str] = list(file.readline().strip().split()[1])
        pwd_start: int = int(file.readline().strip().split()[2])
        pwd_len: int = int(file.readline().strip().split()[2])

        return seed, pwd_start, pwd_len


def char_at(seed: list[str], pos: int) -> str:
    n: int = len(seed)

    while pos >= n:
        m: int = pos - n
        i: int = (isqrt(8 * m + 1) - 1) // 2
        k: int = m - i * (i + 1) // 2
        pos = 2 * i - k

    return seed[pos]


def solve(seed: list[str], pwd_start: int, pwd_len: int) -> str:
    return "".join(char_at(seed, pwd_start - 1 + j) for j in range(pwd_len))


def main() -> None:
    seed, pwd_start, pwd_len = read()
    print(solve(seed, pwd_start, pwd_len))  # part 1
    print(solve(seed, pwd_start + 100_000_000_000_000, pwd_len))  # part 2


if __name__ == "__main__":
    main()
