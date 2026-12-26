CFLAGS = -std=c11 -Wall -Wextra -g -fsanitize=address,undefined -fno-sanitize-recover=undefined

quiz: main.c
	$(CC) $(CFLAGS) -o $@ $<
