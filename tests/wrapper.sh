#!/usr/bin/env bash
# Usage: wrapper.sh <podman|docker> <image>
# Runs the README quick start in a scratch directory using the given engine.
set -euxo pipefail

engine="$1"
image="$2"

scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
cd "$scratch"

common=(--rm --volume "$PWD:/home/ubuntu/repo" --workdir /home/ubuntu/repo)
if [[ "$engine" == podman ]]; then
    "$engine" run "${common[@]}" --userns=keep-id:uid=1000,gid=1000 --user ubuntu "$image" init
else
    "$engine" run "${common[@]}" --user "$(id -u):$(id -g)" "$image" init
fi

test -x polyglot.sh
test -f polyglot.toml
test "$(stat -c %u polyglot.toml)" = "$(id -u)"

# The wrapper must work from a subdirectory.
mkdir -p sub/dir
cd sub/dir
# shellcheck source=/dev/null
source ../../activate.sh
test "$(polyglot --version)" = "$("$engine" run --rm "$image" --version)"
../../polyglot.sh --version

# The working directory must be carried into the container.
test "$(polyglot exec pwd)" = /home/ubuntu/repo/sub/dir

# Initialize and run a puzzle.
mkdir -p ../../day01/part1
cd ../../day01/part1
polyglot puzzle init --language py --day 1 --part 1
test -f meta.toml
test -f .gitignore
test ! -e .git
printf '1\n2\n3\n' > example.txt
expected=$'0 1\n1 2\n2 3'
# Every template greets with its language and then prints the numbered lines.
check_output() {
    test "$(polyglot puzzle run example.txt)" = "Hello World from $1!"$'\n'"$expected"
}
check_output Python
polyglot puzzle build

# Arbitrary commands run in the puzzle directory.
polyglot exec uv add toml
grep -q toml pyproject.toml
check_output Python
test -d "$scratch/.polyglot/cache/uv"
grep -qx '.polyglot/' "$scratch/.gitignore"

# Rust, in a directory that is created on the fly.
polyglot puzzle init -l rs -d 1 -p 1 ../rust
cd ../rust
test -f Cargo.toml
test -f .gitignore
test ! -e .git
cp ../part1/example.txt .
polyglot puzzle build
check_output Rust

# Typst, which has no build step and reads its input through sys.inputs.
polyglot puzzle init -l typst -d 1 -p 1 ../typst
cd ../typst
test -f main.typ
cp ../part1/example.txt .
polyglot puzzle build
check_output Typst

# Bash, which has no build step either.
polyglot puzzle init -l bash -d 1 -p 1 ../bash
cd ../bash
test -f main.sh
cp ../part1/example.txt .
polyglot puzzle build
check_output Bash

# C, built by make; the binary is ignored by git and removed by `make clean`.
polyglot puzzle init -l c -d 1 -p 1 ../c
cd ../c
test -f Makefile
grep -qx main .gitignore
cp ../part1/example.txt .
polyglot puzzle build
test -x main
check_output C
polyglot exec make clean
test ! -e main

# C++, set up like C.
polyglot puzzle init -l c++ -d 1 -p 1 ../cpp
cd ../cpp
test -f Makefile
grep -qx main .gitignore
cp ../part1/example.txt .
polyglot puzzle build
test -x main
check_output C++

# Day and part are inferred from the directory name; without a terminal, confirming is impossible.
polyglot puzzle init -l py --no-confirm ../day-03-part-2
grep -qx 'day = 3' ../day-03-part-2/meta.toml
grep -qx 'part = 2' ../day-03-part-2/meta.toml
polyglot puzzle init -l py --no-confirm ../2026-05-1
grep -qx 'day = 5' ../2026-05-1/meta.toml
grep -qx 'part = 1' ../2026-05-1/meta.toml
if echo y | polyglot puzzle init -l py ../day-04-part-1; then
    echo "init without a terminal unexpectedly succeeded" >&2
    exit 1
fi
test ! -e ../day-04-part-1

# A challenge: the language is assigned, progress is tracked, the lock file is mangled.
cd "$scratch"
cat > polyglot.toml <<'EOF'
[challenge]
mode = "random"
languages = ["py"]
mangle_lock = true
EOF
polyglot challenge init
if grep -q python polyglot.lock; then
    echo "mangled lock file is readable" >&2
    exit 1
fi
polyglot puzzle init --day 2 --part 1 day02
cd day02
polyglot puzzle done
polyglot challenge status | grep -q 'day 02  part 1: python \[done\]'
polyglot challenge unmangle
grep -q 'mode = "random"' ../polyglot.lock

# A second init is refused without --force.
cd "$scratch"
if ./polyglot.sh init; then
    echo "second init unexpectedly succeeded" >&2
    exit 1
fi
./polyglot.sh init --force
