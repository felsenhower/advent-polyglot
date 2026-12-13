#include <cstdlib>
#include <exception>
#include <fstream>
#include <iterator>
#include <print>
#include <ranges>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

std::vector<std::string> load_puzzle(const std::string &filename) {
    std::ifstream file(filename);
    if (!file) {
        throw std::runtime_error("cannot open " + filename);
    }
    const std::string content{std::istreambuf_iterator<char>(file), {}};

    constexpr std::string_view whitespace = " \t\n\v\f\r";
    const auto first = content.find_first_not_of(whitespace);
    if (first == std::string::npos) {
        return {};
    }
    const auto last = content.find_last_not_of(whitespace);
    const std::string_view puzzle = std::string_view{content}.substr(first, last - first + 1);

    return puzzle
        | std::views::split('\n')
        | std::views::transform([](auto line) { return line | std::ranges::to<std::string>(); })
        | std::ranges::to<std::vector>();
}

int main(int argc, char **argv) {
    if (argc < 2) {
        std::println(stderr, "usage: {} <input file>", argv[0]);
        return EXIT_FAILURE;
    }
    try {
        const auto puzzle = load_puzzle(argv[1]);
        std::println("Hello World from C++!");
        for (const auto &[i, line] : std::views::enumerate(puzzle)) {
            std::println("{} {}", i, line);
        }
    } catch (const std::exception &error) {
        std::println(stderr, "{}", error.what());
        return EXIT_FAILURE;
    }
    return EXIT_SUCCESS;
}
