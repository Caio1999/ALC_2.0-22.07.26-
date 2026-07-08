from __future__ import annotations

import subprocess
import sys


COMMANDS = [
    [sys.executable, "scripts/validate.py"],
    [sys.executable, "scripts/corebaseline.py"],
    [sys.executable, "scripts/marksourcestable.py", "--source", "google_keep", "--status", "stable"],
    [sys.executable, "scripts/consolidationcandidates.py"],
]


def main():
    for cmd in COMMANDS:
        print("RUN", " ".join(cmd))
        result = subprocess.run(cmd)
        if result.returncode != 0:
            print("ERRO etapa falhou")
            sys.exit(result.returncode)

    print("OK fechamento operacional pos-keep concluido")


if __name__ == "__main__":
    main()
