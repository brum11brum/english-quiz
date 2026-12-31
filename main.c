#define _POSIX_C_SOURCE 200809L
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

static const char *category_names[] = {
    "articles", "question-word-order", "verb-form", "tense-sequence",
    "word-choice", "preposition", "word-order", "missing-word",
    "spelling", "capitalisation", "punctuation", "register",
};
enum { CATEGORY_COUNT = sizeof category_names / sizeof category_names[0] };
enum { MAX_ENTRIES = 8192 };

static Entry entries[MAX_ENTRIES];
static char data[1024 * 1024];

static int find_category(Str name) {
    for (int i =0; i < CATEGORY_COUNT; i++) {
        if (name.len == strlen(category_names[i]) && memcmp(name.ptr, category_names[i], name.len) == 0) {
            return i;
        }
    }
    return -1;
}

static const char load_command[] =
    "jq -r '[.date, .category, .kind, .wrong, .right, .note] | @tsv' "
    "\"${QUIZ_DIR:-$HOME/Dokumenty/notatki/notes_from_claude}\"/english-mistakes*.jsonl";

int main(int argc, char *argv[])
{
    bool stats = argc == 2 && !(strcmp(argv[1], "stats"));
    if (argc > 1 && !stats) {
        fprintf(stderr, "usage: quiz [stats]\n");
        return 1;
    }

    FILE *out = popen(load_command, "r");
    if (!out) {
        perror("popen");
        return 1;
    }

    size_t len = fread(data, 1, sizeof data, out);
    if (ferror(out) || len == sizeof data) {
        fprintf(stderr, "quiz: input unreadable or too large\n");
        return 1;
    }

    int status = pclose(out);
    if (status != 0) {
        fprintf(stderr, "quiz: jq failed\n");
        return 1;
    }

    size_t entry_count = 0;
    size_t counts[CATEGORY_COUNT] = {0};
    Str input = { data, len };
    while (input.len > 0) {
        Str line = cut(&input, '\n');
        if (entry_count == MAX_ENTRIES) {
            fprintf(stderr, "quiz: more than %d entries\n", MAX_ENTRIES);
            return 1;
        }

        Entry *entry = &entries[entry_count];
        if (!parse_entry(line, entry)) {
            fprintf(stderr, "quiz: line %zu: expected 6 non-empty fields: %.*s\n", entry_count + 1, (int)line.len, line.ptr);
            return 1;
        }

        int category = find_category(entry->field[CATEGORY]);
        if (category < 0) {
            fprintf(stderr, "quiz: line %zu: unknown category: %.*s\n",
                    entry_count +1, (int)line.len, line.ptr);
            return 1;
        }

        counts[category]++;
        entry_count++;
    }

    if (stats) {
        printf("%zu entries\n", entry_count);
        for (int i = 0; i < CATEGORY_COUNT; i++) {
            if (counts[i] > 0) printf("%5zu %s\n", counts[i], category_names[i]);
        }
    }

    return 0;
}
