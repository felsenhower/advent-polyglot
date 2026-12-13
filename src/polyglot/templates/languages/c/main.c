#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char **load_puzzle(const char *filename) {
    FILE *file = fopen(filename, "rb");
    if (!file) {
        perror(filename);
        exit(EXIT_FAILURE);
    }
    fseek(file, 0, SEEK_END);
    long size = ftell(file);
    rewind(file);
    char *content = size < 0 ? NULL : malloc(size + 1);
    if (!content || fread(content, 1, size, file) != (size_t)size) {
        fprintf(stderr, "failed to read %s\n", filename);
        exit(EXIT_FAILURE);
    }
    fclose(file);

    // Strip surrounding whitespace.
    size_t start = 0;
    while (start < (size_t)size && isspace((unsigned char)content[start])) {
        start++;
    }
    size_t end = size;
    while (end > start && isspace((unsigned char)content[end - 1])) {
        end--;
    }
    memmove(content, content + start, end - start);
    content[end - start] = '\0';

    size_t line_count = content[0] ? 1 : 0;
    for (const char *p = content; *p; p++) {
        if (*p == '\n') {
            line_count++;
        }
    }
    char **puzzle = malloc((line_count + 1) * sizeof(char *));
    if (!puzzle) {
        fprintf(stderr, "out of memory\n");
        exit(EXIT_FAILURE);
    }
    size_t n = 0;
    if (line_count > 0) {
        puzzle[n++] = content;
        for (char *p = content; *p; p++) {
            if (*p == '\n') {
                *p = '\0';
                puzzle[n++] = p + 1;
            }
        }
    } else {
        free(content);
    }
    puzzle[n] = NULL;
    return puzzle;
}

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: %s <input file>\n", argv[0]);
        return EXIT_FAILURE;
    }
    char **puzzle = load_puzzle(argv[1]);
    printf("Hello World from C!\n");
    for (size_t i = 0; puzzle[i]; i++) {
        printf("%zu %s\n", i, puzzle[i]);
    }
    free(puzzle[0]);
    free(puzzle);
    return EXIT_SUCCESS;
}
