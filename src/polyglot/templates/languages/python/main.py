import sys
from pathlib import Path

def main():
    puzzle = Path(sys.argv[1]).read_text().strip().splitlines()
    for i, line in enumerate(puzzle):
        print(i, line)

if __name__ == "__main__":
    main()
