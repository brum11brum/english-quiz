#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>

typedef struct {
    const char *ptr;
    size_t len;
} Str;

static Str cut(Str *rest, char sep)
{
    Str part = *rest;
    const char *end = memchr(rest->ptr, sep, rest->len);
    if (end) {
        part.len = (size_t)(end - rest->ptr);
        rest->ptr = end + 1;
        rest->len -= part.len + 1;
    } else {
        rest->ptr += rest->len;
        rest->len = 0;
    }
    return part;
}

enum { DATE, CATEGORY, KIND, WRONG, RIGHT, NOTE, FIELD_COUNT };

typedef struct {
    Str field[FIELD_COUNT];
} Entry;

static bool parse_entry(Str line, Entry *entry)
{
    for (int i = 0; i < FIELD_COUNT; i++) {
        entry->field[i] = cut(&line, '\t');
        if (entry->field[i].len == 0) return false;
    }
    return line.len == 0;
}

static char data[1024 * 1024];

int main(void)
{
    size_t len = fread(data, 1, sizeof data, stdin);
    if (ferror(stdin) || len == sizeof data) {
        fprintf(stderr, "quiz: input unreadable or too large\n");
        return 1;
    }

    size_t entries = 0;
    Str input = { data, len };
    while (input.len > 0) {
        Str line = cut(&input, '\n');
        Entry entry;
        if (parse_entry(line, &entry) == false) {
            fprintf(stderr, "quiz: line %zu: expected 6 non-empty fields: %.*s\n", entries + 1, (int)line.len, line.ptr);
            return 1;
        }
        entries++;
    }

    printf("%zu entries\n", entries);
    return 0;
}
