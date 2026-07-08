#!/usr/bin/env python3
"""
generate_project_map.py

Gera um arquivo project_map.md com a estrutura do projeto.

Uso:
    python generate_project_map.py
"""

from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "project_map.md"

IGNORE_DIRS = {
    ".git",
    "venv",
    ".venv",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".idea",
    ".vscode",
    "build",
    "dist",
}

IGNORE_FILES = {
    "project_map.md",
}


stats = {
    "directories": 0,
    "files": 0,
}

extensions = Counter()


def should_ignore(path: Path) -> bool:
    if path.name in IGNORE_FILES:
        return True

    for part in path.parts:
        if part in IGNORE_DIRS:
            return True

    return False


def build_tree(path: Path, prefix=""):
    entries = [
        p for p in sorted(
            path.iterdir(),
            key=lambda x: (x.is_file(), x.name.lower())
        )
        if not should_ignore(p)
    ]

    lines = []

    for index, entry in enumerate(entries):
        last = index == len(entries) - 1

        connector = "└── " if last else "├── "

        if entry.is_dir():
            stats["directories"] += 1
            lines.append(prefix + connector + entry.name + "/")

            extension = "    " if last else "│   "
            lines.extend(build_tree(entry, prefix + extension))

        else:
            stats["files"] += 1

            ext = entry.suffix.lower()

            if ext:
                extensions[ext] += 1
            else:
                extensions["(sem extensão)"] += 1

            lines.append(prefix + connector + entry.name)

    return lines


tree = build_tree(ROOT)

with OUTPUT.open("w", encoding="utf-8") as f:

    f.write("# Project Map\n\n")

    f.write("Gerado automaticamente por `generate_project_map.py`.\n\n")

    f.write("## Estrutura\n\n")

    f.write("```text\n")
    f.write(ROOT.name + "/\n")

    for line in tree:
        f.write(line + "\n")

    f.write("```\n\n")

    f.write("## Estatísticas\n\n")

    f.write(f"- Diretórios: **{stats['directories']}**\n")
    f.write(f"- Arquivos: **{stats['files']}**\n\n")

    f.write("### Arquivos por extensão\n\n")

    f.write("| Extensão | Quantidade |\n")
    f.write("|----------|-----------:|\n")

    for ext, count in sorted(extensions.items()):
        f.write(f"| `{ext}` | {count} |\n")

print(f"✔ Gerado: {OUTPUT}")
