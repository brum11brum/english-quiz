import subprocess
from pathlib import Path

import pytest

QUIZ = Path(__file__).parent.parent / "quiz"
LINE = b"2026-12-26\tarticles\tpattern\ta wrong\ta right\ta note\n"


@pytest.mark.parametrize("data, expected", [
    (b"", 0),
    (LINE, 1),
    (LINE + LINE, 2),
    (LINE + LINE.rstrip(b"\n"), 2),
])
def test_counts_entries(data, expected):
    result = subprocess.run([QUIZ], input=data, capture_output=True, check=False)
    assert result.returncode == 0, result.stderr.decode()
    assert result.stdout.splitlines()[0] == f"{expected} entries".encode()


@pytest.mark.parametrize("bad_line", [
    (b"a\tb\tc\td\te\n"),
    (b"a\tb\tc\td\te\tf\tg\n"),
    (b"a\tb\tc\td\t\tf\n"),
    (b"   \n"),
])
def test_count_entries_wrong_input(bad_line):
    result = subprocess.run([QUIZ], input=LINE + bad_line, capture_output=True, check=False)
    assert result.returncode == 1
    assert b"line 2" in result.stderr
    assert bad_line in result.stderr


@pytest.mark.parametrize("data, expected", [
    (LINE + LINE.replace(b"articles", b"spelling"), [b"    1 articles", b"    1 spelling"]),
    (LINE.replace(b"articles", b"spelling") + LINE + LINE, [b"    2 articles", b"    1 spelling"]),
    (LINE + LINE.replace(b"articles", b"spelling") + LINE.replace(b"articles", b"spelling"), [b"    1 articles", b"    2 spelling"]),
])
def test_count_entries_categories(data, expected):
    result = subprocess.run([QUIZ], input=data, capture_output=True, check=False)
    assert result.stdout.splitlines()[1:] == expected


def test_count_entries_unknown_category():
    data = LINE + LINE.replace(b"articles", b"word") + LINE.replace(b"articles", b"spelling")
    result = subprocess.run([QUIZ], input=data, capture_output=True, check=False)
    assert result.returncode == 1
    assert b"line 2: unknown category: 2026-12-26\tword\tpattern\ta wrong\ta right\ta note\n" in result.stderr
