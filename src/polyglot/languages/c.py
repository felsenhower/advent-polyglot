from polyglot.languages.base import Language

C = Language(
    name="c",
    aliases=(),
    entry_file="main.c",
    run=("./main", "{input}"),
    build=("make",),
)
