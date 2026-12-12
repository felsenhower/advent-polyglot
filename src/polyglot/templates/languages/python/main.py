import sys
from pathlib import Path


def solve(text: str) -> object:
    # Placeholder: sums all whitespace-separated integers.
    return sum(int(token) for token in text.split())


def main() -> None:
    print(solve(Path(sys.argv[1]).read_text()))


if __name__ == "__main__":
    main()
