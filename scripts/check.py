#!/usr/bin/env python3
"""Lokalne sprawdzenie projektu: ruff (lint + format) oraz terraform (fmt + validate).

Uruchom z dowolnego katalogu:  python3 scripts/check.py
Naprawa automatyczna:          python3 scripts/check.py --fix
Pominięcie kroku:              python3 scripts/check.py --skip terraform

Kod wyjścia: 0 = wszystko OK, 1 = któryś krok się nie powiódł.
Skrypt nie czyta ani nie wypisuje zmiennych środowiskowych z poświadczeniami.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# minor change - 
print("ok")

@dataclass
class Step:
    name: str
    group: str
    cmd: list[str]
    tool: str


def build_steps(fix: bool) -> list[Step]:
    ruff_check = ["ruff", "check", "scripts"]
    ruff_format = ["ruff", "format", "scripts"]
    tf_fmt = ["terraform", "fmt", "-recursive"]
    if fix:
        ruff_check.append("--fix")
    else:
        ruff_format.append("--check")
        tf_fmt += ["-check", "-diff"]

    steps = [
        Step("ruff check", "ruff", ruff_check, "ruff"),
        Step("ruff format", "ruff", ruff_format, "ruff"),
        Step("terraform fmt", "terraform", tf_fmt, "terraform"),
    ]
    # validate wymaga wcześniejszego `terraform init` (katalog .terraform).
    if (ROOT / ".terraform").is_dir():
        steps.append(
            Step("terraform validate", "terraform", ["terraform", "validate"], "terraform")
        )
    return steps


def run(step: Step) -> bool:
    if shutil.which(step.tool) is None:
        print(f"SKIP  {step.name}: brak '{step.tool}' w PATH")
        return True
    result = subprocess.run(step.cmd, cwd=ROOT, capture_output=True, text=True)
    ok = result.returncode == 0
    print(f"{'OK  ' if ok else 'FAIL'}  {step.name}")
    if not ok:
        print((result.stdout + result.stderr).rstrip())
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fix", action="store_true", help="napraw formatowanie")
    parser.add_argument(
        "--skip",
        action="append",
        default=[],
        choices=["ruff", "terraform"],
        help="pomiń grupę kroków",
    )
    args = parser.parse_args()

    steps = [s for s in build_steps(args.fix) if s.group not in args.skip]
    failed = [s.name for s in steps if not run(s)]

    if failed:
        print(f"\nNiepowodzenia: {', '.join(failed)}")
        return 1
    print("\nWszystko OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
