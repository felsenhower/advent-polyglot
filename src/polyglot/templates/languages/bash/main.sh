set -euo pipefail

load_puzzle() {
    local input_file="$1"
    mapfile -t puzzle < "$input_file"
}

main() (
    input_file="$1"
    load_puzzle "$input_file"
    echo "Hello World from Bash!"

    for i in "${!puzzle[@]}"; do
        echo "$i ${puzzle[i]}"
    done
)

main "$@"