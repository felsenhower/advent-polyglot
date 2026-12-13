#let main() = {
  let puzzle = read(sys.inputs.input_file).trim().split("\n")
  for (i, line) in puzzle.enumerate() {
    str(i) + " " + line + "\n"
  }
}

#metadata(main) <main>
