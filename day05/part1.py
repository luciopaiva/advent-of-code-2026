import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Button:
    action: str
    arguments: tuple[str, ...] = ()

    def press(self, value: int) -> int:
        if self.action == "append":
            return int(str(value) + self.arguments[0])
        if self.action == "multiply":
            return value * int(self.arguments[0])
        if self.action == "divide":
            return value // int(self.arguments[0])
        if self.action == "replace":
            old, new = self.arguments
            return int(str(value).replace(old, new))
        if self.action == "oct":
            return int(format(value, "o"))
        if self.action == "bksp":
            return value // 10
        raise ValueError(f"Unknown action: {self.action}")


def parse_buttons(text: str) -> list[Button]:
    buttons = []
    for token in text.split():
        if not token.startswith("[") or not token.endswith("]"):
            raise ValueError(f"Invalid button: {token}")
        label = token[1:-1]
        if label in {"oct", "bksp"}:
            button = Button(label)
        elif re.fullmatch(r"[0-9]+->[0-9]+", label):
            button = Button("replace", tuple(label.split("->")))
        elif re.fullmatch(r"[*/][0-9]+", label):
            action = "multiply" if label[0] == "*" else "divide"
            button = Button(action, (label[1:],))
        elif re.fullmatch(r"[0-9]+", label):
            button = Button("append", (label,))
        else:
            raise ValueError(f"Invalid button: {token}")
        buttons.append(button)
    return buttons


def solve(text: str) -> int:
    buttons = parse_buttons(text)
    reached = {0}
    total = 0
    commands: list[Button] = []

    def visit() -> None:
        nonlocal total
        if len(commands) < 3:
            for button in buttons:
                commands.append(button)
                visit()
                commands.pop()

        value = 0
        for button in commands:
            value = button.press(value)
        if value not in reached:
            reached.add(value)
            total += value

    visit()
    return total


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("input.txt")
    print(solve(input_path.read_text()))
