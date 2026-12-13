#!/bin/sh
# Sets up the current directory for advent-polyglot with whichever container engine is installed.
set -eu

VERSION="0.1.0"
IMAGE="ghcr.io/felsenhower/advent-polyglot:$VERSION"

if command -v podman >/dev/null 2>&1; then
    exec podman run --rm --volume "$PWD":/home/ubuntu/repo --workdir /home/ubuntu/repo \
        --userns=keep-id:uid=1000,gid=1000 --user ubuntu \
        "$IMAGE" init "$@"
elif command -v docker >/dev/null 2>&1; then
    exec docker run --rm --volume "$PWD":/home/ubuntu/repo --workdir /home/ubuntu/repo \
        --user "$(id -u):$(id -g)" \
        "$IMAGE" init "$@"
else
    echo "init.sh: neither podman nor docker is installed" >&2
    exit 1
fi
