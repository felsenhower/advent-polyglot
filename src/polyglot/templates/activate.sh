# Source this file to get a `polyglot` command that works from any subdirectory.
if [ -n "${BASH_VERSION:-}" ]; then
    _polyglot_source="${BASH_SOURCE[0]}"
elif [ -n "${ZSH_VERSION:-}" ]; then
    _polyglot_source="${(%):-%x}"
else
    echo "activate.sh: only bash and zsh are supported" >&2
    return 1
fi

POLYGLOT_ROOT="$(cd "$(dirname "$_polyglot_source")" && pwd -P)"
export POLYGLOT_ROOT
unset _polyglot_source

polyglot() {
    "$POLYGLOT_ROOT/polyglot.sh" "$@"
}
