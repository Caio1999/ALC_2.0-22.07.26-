#!/usr/bin/env python3
"""
validate.py — Supervisor automático do ALC 2.0

Proposito (permanente, nunca precisa ser reescrito):
Rodar toda a suite de testes do projeto e dar um veredito claro: ACEITO ou
REJEITADO. Existe para que codigo gerado pelo modelo local (via Continue)
nunca seja aceito "de olho" — sempre passa por este portao antes de ser
considerado parte do projeto.

Uso:
    python scripts/validate.py

Este script NUNCA precisa ser alterado quando voce adicionar um novo parser,
uma nova fase, um novo teste. Ele sempre roda "tudo que existir em tests/".
Se voce adicionar um teste novo em tests/test_algumacoisa.py, este script ja
vai rodar ele automaticamente na proxima execucao, sem nenhuma edicao aqui.

Isso implementa na pratica o Principio de Determinismo do BLUEPRINT.md:
a mesma pergunta ("meu codigo esta correto?") sempre passa pelo mesmo
processo, nunca depende de julgamento manual variavel.
"""

import subprocess
import sys
from datetime import datetime


def run_tests() -> bool:
    print("=" * 60)
    print(f"ALC 2.0 — Validacao automatica — {datetime.now().isoformat()}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
        capture_output=True,
        text=True,
    )

    print(result.stdout)
    if result.stderr:
        print(result.stderr)

    return result.returncode == 0


def main() -> None:
    passed = run_tests()

    print("=" * 60)
    if passed:
        print("RESULTADO: ACEITO")
        print("Todos os testes passaram. O codigo gerado pode ser mantido.")
        print("=" * 60)
        sys.exit(0)
    else:
        print("RESULTADO: REJEITADO")
        print("Pelo menos um teste falhou. Copie a mensagem de erro acima")
        print("e devolva ao modelo local (Continue) pedindo correcao.")
        print("Nao aceite o codigo ate este script retornar ACEITO.")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
