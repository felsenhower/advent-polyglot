set -euo pipefail

main() (
    input_file="$1"

    mapfile -t puzzle < "$input_file"

    for i in "${!puzzle[@]}"; do
        echo "$i ${puzzle[i]}"
    done
)

main "$@"