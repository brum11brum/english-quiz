import json
import os
import subprocess
from pathlib import Path

import pytest

QUIZ = Path(__file__).parent.parent / "quiz"
ALLOWED_APP_ARGUMENTS = ["stats"]
ENTRY = {
    "date": "2026-12-26",
    "category": "articles",
    "kind": "pattern",
    "wrong": "a wrong",
    "right": "a right",
    "note": "a note",
}
NO_NOTE = {key: value for key, value in ENTRY.items() if key != "note"}


def json_lines(*entries):
    return "".join(json.dumps(entry) + "\n" for entry in entries)


def run_quiz(folder, text, *args):
    (folder / "english-mistakes.jsonl").write_text(text)
    env = {**os.environ, "QUIZ_DIR": str(folder)}
    return subprocess.run(
        [QUIZ, *args], env=env, capture_output=True, text=True, check=False
    )


def test_run_quiz_passes_with_no_arguments(tmp_path):
    result = run_quiz(tmp_path, json_lines(ENTRY))
    assert result.returncode == 0
    assert not result.stdout


@pytest.mark.parametrize("arguments", ALLOWED_APP_ARGUMENTS)
def test_run_quiz_passes_with_allowed_arguments(arguments, tmp_path):
    result = run_quiz(tmp_path, json_lines(ENTRY), arguments)
    assert result.returncode == 0
    assert result.stdout


@pytest.mark.parametrize("arguments", [["foo"], ["stats", "foo"]])
def test_run_quiz_fails_with_invalid_arguments(arguments, tmp_path):
    result = run_quiz(tmp_path, json_lines(ENTRY), *arguments)
    assert result.returncode == 1
    assert "usage" in result.stderr


@pytest.mark.parametrize(
    "data, expected",
    [
        ("", 0),
        (json_lines(ENTRY), 1),
        (json_lines(ENTRY, ENTRY), 2),
        (json_lines(ENTRY, ENTRY).rstrip("\n"), 2),
    ],
)
def test_counts_entries(data, expected, tmp_path):
    result = run_quiz(tmp_path, data, "stats")
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines()[0] == f"{expected} entries"


@pytest.mark.parametrize(
    "bad_line, expected",
    [
        (
            json_lines(ENTRY, NO_NOTE),
            "2026-12-26\tarticles\tpattern\ta wrong\ta right\t\n",
        ),
        (
            json_lines(ENTRY, {**ENTRY, "right": ""}),
            "2026-12-26\tarticles\tpattern\ta wrong\t\ta note\n",
        ),
    ],
)
def test_count_entries_wrong_input(bad_line, expected, tmp_path):
    result = run_quiz(tmp_path, bad_line, "stats")
    assert result.returncode == 1
    assert "line 2" in result.stderr
    assert expected in result.stderr


@pytest.mark.parametrize(
    "data, expected",
    [
        (
            json_lines(ENTRY, {**ENTRY, "category": "spelling"}),
            ["    1 articles", "    1 spelling"],
        ),
        (
            json_lines({**ENTRY, "category": "spelling"}, ENTRY, ENTRY),
            ["    2 articles", "    1 spelling"],
        ),
        (
            json_lines(
                ENTRY,
                {**ENTRY, "category": "spelling"},
                {**ENTRY, "category": "spelling"},
            ),
            ["    1 articles", "    2 spelling"],
        ),
    ],
)
def test_count_entries_categories(data, expected, tmp_path):
    result = run_quiz(tmp_path, data, "stats")
    assert result.stdout.splitlines()[1:] == expected


def test_count_entries_unknown_category(tmp_path):
    data = json_lines(
        ENTRY, {**ENTRY, "category": "word"}, {**ENTRY, "category": "spelling"}
    )
    result = run_quiz(tmp_path, data, "stats")
    assert result.returncode == 1
    assert (
        "line 2: unknown category: 2026-12-26\tword\tpattern\ta wrong\ta right\ta note\n"
        in result.stderr
    )


def test_broken_json_input(tmp_path):
    broken_data = json_lines(ENTRY) + '{"date": }'
    result = run_quiz(tmp_path, broken_data, "stats")
    assert result.returncode == 1
    assert "jq failed" in result.stderr


def test_missing_folder():
    env = {**os.environ, "QUIZ_DIR": "nonexistent"}
    result = subprocess.run(
        [QUIZ], env=env, capture_output=True, text=True, check=False
    )
    assert result.returncode == 1
    assert "jq failed" in result.stderr
