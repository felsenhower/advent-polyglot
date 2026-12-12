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
    "$engine" info --format '{{.SecurityOptions}}' || true
    ls -ld "$PWD"
    "$engine" run "${common[@]}" --user "$(id -u):$(id -g)" --entrypoint bash "$image" -c 'id; ls -ld .; touch probe' || true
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

# A second init is refused without --force.
cd "$scratch"
if ./polyglot.sh init; then
    echo "second init unexpectedly succeeded" >&2
    exit 1
fi
./polyglot.sh init --force
