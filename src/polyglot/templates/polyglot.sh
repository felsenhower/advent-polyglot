#!/usr/bin/env bash
set -euo pipefail

image="@IMAGE@"
mount="/home/ubuntu/repo"

root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
cwd="$(pwd -P)"
if [[ "$cwd" != "$root" && "$cwd" != "$root"/* ]]; then
    echo "polyglot: must be run inside $root" >&2
    exit 1
fi

args=(run --rm -i --volume "$root:$mount" --workdir "$mount${cwd#"$root"}")
if [[ -t 0 && -t 1 ]]; then
    args+=(-t)
fi

# Rootless podman maps the host user to uid 1000; docker runs as the host uid.
if command -v podman >/dev/null; then
    engine=podman
    args+=(--userns=keep-id:uid=1000,gid=1000 --user ubuntu)
elif command -v docker >/dev/null; then
    engine=docker
    args+=(--user "$(id -u):$(id -g)")
    if [[ "$(id -u)" != 1000 ]]; then
        args+=(--env HOME=/tmp)
    fi
else
    echo "polyglot: neither podman nor docker found" >&2
    exit 1
fi

exec "$engine" "${args[@]}" "$image" "$@"
