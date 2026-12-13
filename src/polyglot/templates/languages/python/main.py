import sys
from pathlib import Path

def load_puzzle(filename):
    return Path(filename).read_text().strip().splitlines()

def main():
    puzzle = load_puzzle(sys.argv[1])
    print("Hello World from Python!")
    for i, line in enumerate(puzzle):
        print(i, line)

if __name__ == "__main__":
    main()
