# advent-polyglot

Solve [Advent of Code](https://adventofcode.com/) puzzles in a variety of [programming languages](#supported-programming-languages). If you'd like a [challenge](#challenges) (e.g. randomized programming languages), you can do that too.

## Dependencies

- A docker-compatible container engine (I highly recommend `podman`!)
- A shell, e.g. bash or zsh

## Quick Start

Go to the directory in which you want to solve the Advent of Code puzzles. Now run:

```shell
$ curl -LsSf https://raw.githubusercontent.com/felsenhower/advent-polyglot/refs/heads/main/init.sh | sh
$ tree
.
├── activate.sh
├── polyglot.sh
└── polyglot.toml
$ source activate.sh
$ polyglot
usage: polyglot [-h] [--version] {init,languages,exec,puzzle,challenge} ...

positional arguments:
  {init,languages,exec,puzzle,challenge}
    init                set up the current directory
    languages           list supported languages
    exec                run a command in the container
    puzzle              work on the puzzle in the current directory
    challenge           manage the challenge mode and progress

options:
  -h, --help            show this help message and exit
  --version             show program's version number and exit
```

Now, you'll probably want to [solve a puzzle](#solving-a-puzzle) or [set up a challenge](#challenges).

## Advanced usage.

The automatic `init.sh` script that is used in the example above uses `podman` if it is installed and `docker` otherwise. It always pulls the image version that belongs to the script. To use a specific release, take the script from its tag instead:

```shell
$ curl -LsSf https://raw.githubusercontent.com/felsenhower/advent-polyglot/refs/tags/v0.1.0/init.sh | sh
```

If you'd rather not pipe a script into your shell, run the container yourself. The image reference without a tag means `latest`; add `:0.1.0` (or any other [version](#versions)) to pin a release:

```shell
# Podman
$ podman run --rm --volume "$PWD":/home/ubuntu/repo --workdir /home/ubuntu/repo \
    --userns=keep-id:uid=1000,gid=1000 --user ubuntu \
    ghcr.io/felsenhower/advent-polyglot init

# Docker
$ docker run --rm --volume "$PWD":/home/ubuntu/repo --workdir /home/ubuntu/repo \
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

```shell
$ ./polyglot.sh --version

# or:

$ source activate.sh
$ polyglot --version
```

In the following, we'll use the `polyglot` command for all further examples.

### Versions

The image and the tool share one version (see `pyproject.toml`), and every release is published as `ghcr.io/felsenhower/advent-polyglot:<version>`. `latest` always points to the newest release.

```shell
$ podman pull ghcr.io/felsenhower/advent-polyglot:latest   # newest release
$ podman pull ghcr.io/felsenhower/advent-polyglot:0.1.0    # a specific release
```

(Use `docker pull` if you use Docker.) The generated `polyglot.sh` pins the exact version that created it, so a repository keeps working with the version it was set up with, even after `latest` moves on. To update it, run the init script of the new version again with `--force`, e.g. `curl -LsSf <url of init.sh> | sh -s -- --force`.

## Solving a puzzle

Every puzzle part lives in its own directory, which you can name as you like. `puzzle init` creates it:

```bash
$ polyglot puzzle init -l python day-01-part-1 # "py" works too; see `polyglot languages`
Detected day 1, part 1 from 'day-01-part-1'. Correct? [Y/n] 
Initialized project `day-01-part-1`
Initialized day 1 part 1 for python (main.py).
$ cd day-01-part-1
$ polyglot puzzle run example.txt              # build and run your solution
$ polyglot puzzle build                        # only build
```

`puzzle init` writes a template and a `meta.toml` that remembers the language, day and part.
Without a directory argument, it initializes the current directory.
Solutions read their input from the file given to `puzzle run` (default: `input.txt`).

To run any other command inside the container, in the current directory, use `exec`:

```bash
$ polyglot exec uv add numpy
```

Package caches are kept in `.polyglot/cache` (git-ignored), so they survive between runs.

## Challenges

By default, you can solve every puzzle in any language you like. Challenges add constraints.
Configure them in `polyglot.toml`, then run `polyglot challenge init` to create `polyglot.lock`, which stores your progress and choices.

| `mode`   | Behavior                                                                                         |
| -------- | ------------------------------------------------------------------------------------------------ |
| `free`   | No restrictions. You pass the language to `puzzle init` with `--language`.                     |
| `random` | Every puzzle is assigned a random language from `languages`, evenly spread. Omit the language.   |
| `pool`   | You choose, but each language in `languages` can only be used `uses_per_language` times.         |

`part_language` decides whether both parts of a day must use the `same` language, `different` languages, or `free` (no rule).
`days` selects the classic 25-day or the newer 12-day event.

```bash
$ polyglot puzzle init --day 3 --part 1    # random mode: uses the assigned language
$ polyglot puzzle done                     # mark the puzzle as solved
$ polyglot challenge status                # progress so far (assignments of untouched days stay hidden)
```

Restrictions can be bypassed with `puzzle init --force`; such puzzles are marked as forced and don't use up pool entries.
With `mangle_lock = true` (or `polyglot challenge mangle`), `polyglot.lock` is base64-encoded, so you can't spoil yourself when looking at a diff. `polyglot challenge unmangle` reverts that.

## Supported Programming Languages

- Bash
- C
- C++
- Python
- Rust
- Typst

## Building the Container Locally

If you want to modify the image and build it locally, you can do that:

```shell
$ git clone https://github.com/felsenhower/advent-polyglot.git
$ cd advent-polyglot
$ make image
```

This requires `Make`, `m4`, and a Docker-compatible container engine. Run `make image ENGINE=docker` if you want to use `docker` instead of `podman`.

The tag `polyglot:dev` is what `polyglot init` pins into the generated `polyglot.sh` by default, so no build arguments are needed.

Next, modify the command from the [Quick Start](#quick-start) to use your locally built image:

```shell
$ podman run --rm --volume "$PWD":/home/ubuntu/repo --workdir /home/ubuntu/repo \
    --userns=keep-id:uid=1000,gid=1000 --user ubuntu \
    polyglot:dev init
```
