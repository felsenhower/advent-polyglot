use std::{env, fs};

fn load_puzzle(filename: &str) -> Vec<String> {
    let content = fs::read_to_string(filename).expect("failed to read the input file");
    content.trim().lines().map(|line| line.to_string()).collect()
}

fn main() {
    let path = env::args().nth(1).expect("usage: main <input file>");
    let puzzle = load_puzzle(&path);
    println!("Hello World from Rust!");
    for (i, line) in puzzle.iter().enumerate() {
        println!("{i} {line}");
    }
}
