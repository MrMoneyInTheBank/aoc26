from collections import deque
from dataclasses import dataclass
from enum import Enum
import sys


class Modifier(Enum):
    APP = 1
    MULT = 2
    DIV = 3
    REP = 4
    OCT = 5
    BKSP = 6


type OperationValueType = int
type RepValueType = tuple[int, int]
type TransformationValueType = None

type ButtonValueType = OperationValueType | RepValueType | TransformationValueType


@dataclass
class Button:
    modifier: Modifier
    value: ButtonValueType

    def execute(self, state: list[int]) -> list[int]:
        if self.modifier == Modifier.APP:
            assert isinstance(self.value, int)
            if state == [0]:
                return [self.value]
            else:
                return state + [self.value]
        elif self.modifier == Modifier.MULT:
            assert isinstance(self.value, int)
            if state == [0] or self.value == 0:
                return [0]

            product: list[int] = []
            carry: int = 0

            for digit in reversed(state):
                carry, dig = divmod(digit * self.value + carry, 10)
                product.append(dig)

            while carry:
                carry, digit = divmod(carry, 10)
                product.append(digit)

            return product[::-1]
        elif self.modifier == Modifier.DIV:
            assert isinstance(self.value, int)
            assert self.value != 0

            quotient: list[int] = []
            remainder: int = 0
            for digit in state:
                q, remainder = divmod(remainder * 10 + digit, self.value)
                if q or quotient:
                    quotient.append(q)
            return quotient or [0]
        elif self.modifier == Modifier.REP:
            assert isinstance(self.value, tuple)
            replaced: list[int] = [
                self.value[1] if digit == self.value[0] else digit for digit in state
            ]

            idx: int = 0
            while idx < len(replaced) and replaced[idx] == 0:
                idx += 1

            return replaced[idx:] if idx < len(replaced) else [0]
        elif self.modifier == Modifier.OCT:
            number: int = int("".join(map(str, state)))
            return [int(d) for d in format(number, "o")]
        elif self.modifier == Modifier.BKSP:
            return state[:-1] if len(state) > 1 else [0]
        else:
            raise RuntimeError("ya done goofed")


def read() -> list[Button]:
    raw_input: list[str] = input("Enter puzzle input: ").split(" ")
    buttons: list[Button] = []

    for button in raw_input:
        if button == "[bksp]":
            buttons.append(Button(Modifier.BKSP, None))
        elif button == "[oct]":
            buttons.append(Button(Modifier.OCT, None))
        elif len(button) == 3:
            buttons.append(Button(Modifier.APP, int(button[1])))
        elif len(button) == 4:
            if button[1] == "*":
                buttons.append(Button(Modifier.MULT, int(button[2])))
            elif button[1] == "/":
                buttons.append(Button(Modifier.DIV, int(button[2])))
        elif len(button) == 6:
            pair: tuple[int, int] = (int(button[1]), int(button[4]))
            buttons.append(Button(Modifier.REP, pair))

    return buttons


def solve(buttons: list[Button], limit: bool = False) -> int:
    states: deque[list[int]] = deque([[0]])
    seen: set[int] = set()
    iter_count: int = 0

    while states:
        if limit and iter_count == 3:
            break
        num_states: int = len(states)
        for _ in range(num_states):
            state: list[int] = states.popleft()
            for button in buttons:
                new_state: list[int] = button.execute(state)
                if len(new_state) > 4:
                    continue
                value: int = int("".join(map(str, new_state)))
                if value in seen:
                    continue
                seen.add(value)
                states.append(new_state)
        iter_count += 1

    return sum(seen)


def main(*args) -> None:
    print(*args, sep="\n")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        main(solve(read(), True))
    else:
        main(solve(read()))
