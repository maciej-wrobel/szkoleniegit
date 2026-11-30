#!/usr/bin/env bash
# Uruchamiany raz po utworzeniu kontenera (postCreateCommand).
# Nie wypisuje zmiennych środowiskowych z poświadczeniami.
set -euo pipefail

cd "$(dirname "$0")/.."

# jq jest potrzebny hookowi .github/hooks/tf-check.sh
if ! command -v jq >/dev/null 2>&1; then
  sudo apt-get update -qq
  sudo apt-get install -y -qq jq
fi

# ruff do scripts/check.py
python3 -m pip install --quiet --user ruff

# vm.tf.disabled czyta ~/.ssh/id_ed25519.pub, więc klucz musi istnieć
if [[ ! -f "$HOME/.ssh/id_ed25519.pub" ]]; then
  mkdir -p "$HOME/.ssh"
  ssh-keygen -t ed25519 -N "" -f "$HOME/.ssh/id_ed25519" -C "szkolenie" >/dev/null
fi

# Pobiera providery (nie wymaga poświadczeń Azure)
terraform init -input=false

echo "Gotowe. Sprawdź środowisko:  python3 scripts/check.py"
if [[ -z "${ARM_CLIENT_ID:-}" ]]; then
  echo "Uwaga: brak ARM_* (dodaj Codespaces secrets i przeładuj okno), plan/apply nie zadziała."
fi
