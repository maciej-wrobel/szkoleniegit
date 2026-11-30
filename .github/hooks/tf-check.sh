#!/usr/bin/env bash
# postToolUse (hook Copilota): po edycji pliku .tf robi `terraform fmt` i `validate`.
# Przy błędzie zwraca JSON z additionalContext, żeby agent sam poprawił kod.
# Wymaga jq; bez niego hook po prostu nic nie robi.

command -v jq >/dev/null 2>&1 || exit 0

input=$(cat)

# Tylko narzędzia edytujące pliki i tylko gdy w payloadzie jest ścieżka *.tf
grep -Eqi '"(toolName|tool_name)"[[:space:]]*:[[:space:]]*"(edit|create|write|str_replace[A-Za-z_]*|replace_string_in_file|create_file|insert_edit_into_file|apply_patch)"' <<<"$input" || exit 0
grep -Eq '\.tf([^[:alnum:]_.]|$)' <<<"$input" || exit 0

cd "$(dirname "$0")/../.." || exit 0

terraform fmt >/dev/null 2>&1

report() {
  jq -n --arg msg "$1" '{additionalContext: $msg}'
}

if [[ ! -d .terraform ]]; then
  report "Nie uruchomiono jeszcze 'terraform init', więc nie da się zwalidować zmian. Uruchom 'terraform init'."
  exit 0
fi

if ! out=$(terraform validate -no-color 2>&1); then
  report "terraform validate zgłasza błędy po edycji pliku .tf. Popraw je:
${out}"
fi

exit 0
