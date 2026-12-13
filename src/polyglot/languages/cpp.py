from polyglot.languages.base import Language

CPP = Language(
    name="cpp",
    aliases=("c++",),
    entry_file="main.cpp",
    run=("./main", "{input}"),
    build=("make",),
)
