---
name: plan-review
description: Uruchamia terraform plan i oddaje go do recenzji agentowi tf-reviewer (zgodność z demo, koszt, bezpieczeństwo). Użyj, gdy użytkownik prosi o recenzję planu Terraforma przed apply.
---

## Instrukcje

1. Uruchom w terminalu `terraform plan -no-color -input=false` (tylko to, niczego więcej).
2. Jeśli plan zakończył się błędem, wyjaśnij przyczynę i zaproponuj poprawkę. Nie uruchamiaj `apply`.
3. W przeciwnym razie przekaż plan agentowi `tf-reviewer` (`.github/agents/tf-reviewer.agent.md`) jako subagentowi
   i pokaż jego werdykt bez skracania. Jeśli subagenci nie są dostępni, zastosuj samodzielnie checklistę z tego pliku.
4. Zakończ jednym zdaniem: bezpieczne do apply albo wymaga poprawek (jakich). Nie uruchamiaj `terraform apply`.
   Decyzję podejmuje użytkownik.
