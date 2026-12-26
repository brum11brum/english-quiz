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
        cut(&input, '\n');
        entries++;
    }

    printf("%zu entries\n", entries);
    return 0;
}
