#let load_puzzle(filename) = {
  read(filename).trim().split("\n")
}

#let main() = {
  let puzzle = load_puzzle(sys.inputs.input_file)
  "Hello World from Typst!\n"
  for (i, line) in puzzle.enumerate() {
    str(i) + " " + line + "\n"
  }
}

#metadata(main) <main>
