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

FAIL_CMD = [sys.executable, "-c", "raise SystemExit(1)"]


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


def test_run_reports_ok_and_fail(capsys):
    ok = check.Step("good", "ruff", [sys.executable, "-c", "pass"], sys.executable)
    bad = check.Step("bad", "ruff", FAIL_CMD, sys.executable)
    assert check.run(ok) is True
    assert check.run(bad) is False
    out = capsys.readouterr().out
    assert "OK" in out and "FAIL" in out


def test_main_success(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["check.py"])
    monkeypatch.setattr(check, "build_steps", lambda fix: [])
    assert check.main() == 0
    out = capsys.readouterr().out
    assert out.startswith("ok") and "Wszystko OK" in out


def test_main_failure(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["check.py", "--skip", "terraform"])
    step = check.Step("bad", "ruff", FAIL_CMD, sys.executable)
    monkeypatch.setattr(check, "build_steps", lambda fix: [step])
    assert check.main() == 1
    assert "Niepowodzenia: bad" in capsys.readouterr().out


def test_build_steps_adds_validate_with_init(monkeypatch, tmp_path):
    (tmp_path / ".terraform").mkdir()
    monkeypatch.setattr(check, "ROOT", tmp_path)
    assert "terraform validate" in [s.name for s in check.build_steps(fix=False)]


def test_help_exits_zero():
    result = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
    assert result.returncode == 0
    assert "--fix" in result.stdout
