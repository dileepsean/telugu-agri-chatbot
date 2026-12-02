"""The fixed 20-question set must retrieve the expected note."""

import subprocess
import sys
from pathlib import Path

from eval.run_eval import PASS_TOP3, evaluate

ROOT = Path(__file__).resolve().parents[1]


def test_top3_hit_rate_meets_the_bar():
    result = evaluate()
    assert result["n"] == 20
    assert result["top3_rate"] >= PASS_TOP3
    assert result["top1_rate"] >= 0.80


def test_both_languages_are_in_the_set():
    result = evaluate()
    langs = {row["lang"] for row in result["rows"]}
    assert langs == {"en", "te"}


def test_app_file_compiles():
    subprocess.check_call([sys.executable, "-m", "py_compile", str(ROOT / "app.py")])
