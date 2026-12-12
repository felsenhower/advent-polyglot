use std::{env, fs};

fn main() {
    let path = env::args().nth(1).expect("usage: main <input file>");
    let puzzle = fs::read_to_string(path).expect("failed to read the input file");
    for (i, line) in puzzle.trim().lines().enumerate() {
        println!("{i} {line}");
    }
}
