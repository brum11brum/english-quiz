#include <stdio.h>

static char data[1024 * 1024];

int main(void)
{
    size_t len = fread(data, 1, sizeof data, stdin);
    if (ferror(stdin) || len == sizeof data) {
        fprintf(stderr, "quiz: input unreadable or too large\n");
        return 1;
    }

    size_t entries = 0;
    for (size_t i = 0; i < len; i++) {
        if (data[i] == '\n') entries++;
    }
    if (len > 0 && data[len - 1] != '\n') {
        entries++;
    }

    printf("%zu entries\n", entries);
    return 0;
}
