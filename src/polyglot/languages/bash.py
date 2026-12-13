from polyglot.languages.base import Language

BASH = Language(
    name="bash",
    aliases=("sh",),
    entry_file="main.sh",
    run=("bash", "main.sh", "{input}"),
)
