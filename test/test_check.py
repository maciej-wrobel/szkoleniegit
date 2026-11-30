"""Proste testy dla scripts/check.py (uruchom: pytest)."""

import importlib.util
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check.py"

spec = importlib.util.spec_from_file_location("check", SCRIPT)
check = importlib.util.module_from_spec(spec)
sys.modules["check"] = check
spec.loader.exec_module(check)


def test_build_steps_check_mode():
    steps = {s.name: s.cmd for s in check.build_steps(fix=False)}
    assert "--check" in steps["ruff format"]
    assert "--fix" not in steps["ruff check"]
    assert "-check" in steps["terraform fmt"]


def test_build_steps_fix_mode():
    steps = {s.name: s.cmd for s in check.build_steps(fix=True)}
    assert "--fix" in steps["ruff check"]
    assert "--check" not in steps["ruff format"]
    assert "-check" not in steps["terraform fmt"]


def test_run_skips_missing_tool(capsys):
    step = check.Step("fake", "ruff", ["x"], "narzedzie-ktorego-nie-ma-xyz")
    assert check.run(step) is True
    assert "SKIP" in capsys.readouterr().out


def test_help_exits_zero():
    result = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
    assert result.returncode == 0
    assert "--fix" in result.stdout
