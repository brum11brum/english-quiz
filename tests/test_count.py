import subprocess
from pathlib import Path

import pytest

QUIZ = Path(__file__).parent.parent / "quiz"


@pytest.mark.parametrize("data, expected", [
    (b"", 0),
    (b"one\n", 1),
    (b"one\ntwo\n", 2),
    (b"one\ntwo", 2),
])
def test_counts_entries(data, expected):
    result = subprocess.run([QUIZ], input=data, capture_output=True)
    assert result.returncode == 0, result.stderr.decode()
    assert result.stdout == f"{expected} entries\n".encode()
