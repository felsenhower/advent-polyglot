# advent-polyglot

Solve [Advent of Code](https://adventofcode.com/) puzzles in a variety of [programming languages](#supported-programming-languages). If you'd like a [challenge](#challenges) (e.g. randomized programming languages), you can do that too.

## Dependencies

- A docker-compatible container engine (I highly recommend `podman`![^podman])
- A shell, e.g. bash or zsh

## Quick start

Go to the directory in which you want to solve the Advent of Code puzzles. To initialize `polyglot`, simply run:

```bash
# Podman
podman run --rm --volume "$PWD":/home/ubuntu/repo --workdir /home/ubuntu/repo \
    --userns=keep-id:uid=1000,gid=1000 --user ubuntu \
    ghcr.io/felsenhower/advent-polyglot init

# Docker
docker run --rm --volume "$PWD":/home/ubuntu/repo --workdir /home/ubuntu/repo \
    --user "$(id -u):$(id -g)" \
    ghcr.io/felsenhower/advent-polyglot init
```

This will create the following files:

```
.
├── activate.sh     # Activates the "polyglot" shorthand on the shell.
├── polyglot.sh     # Wrapper script for the "polyglot"
|                   # tool inside the Docker container.
└── polyglot.toml   # Configuration.
```

You can either run `./polyglot.sh` directly or source `activate.sh` once to get the `polyglot` command on your shell, even in all subdirectories.

```bash
./polyglot.sh --version

# - or: -

source activate.sh
polyglot --version
```

## Challenges

TODO

## Supported Programming Languages

TODO