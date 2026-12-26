#!/usr/bin/env python3
"""Copia as skills pessoais do Claude para skills/ e atualiza a lista no README.

Uso: python3 scripts/sync_skills.py [pasta-das-skills-sincronizadas]

Skills da Anthropic e de plugins de terceiros ficam de fora. Uma skill apagada
no Claude continua salva aqui. Este script não faz commit nem push.
"""
import json
import re
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEST = REPO / "skills"
README = REPO / "README.md"
START, END = "<!-- skills:inicio -->", "<!-- skills:fim -->"


def find_source():
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    found = list(Path.home().glob(".claude/skills/synced/*/manifest.json"))
    if len(found) != 1:
        sys.exit(f"ERRO: esperava 1 manifest.json de skills, encontrei {len(found)}")
    return found[0].parent


def description(folder):
    text = (folder / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"^description:\s*(.+)$", text, re.M)
    return m.group(1).strip().strip("\"'").replace("|", "\\|") if m else ""


def main():
    source = find_source()
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    own = [s["name"] for s in manifest["skills"] if s.get("isOwn") is True]
    if not own:
        sys.exit("ERRO: nenhuma skill pessoal no manifest; nada foi alterado")

    DEST.mkdir(exist_ok=True)
    for name in own:
        if not re.fullmatch(r"[\w-]+", name):
            sys.exit(f"ERRO: nome de skill inesperado: {name!r}")
        src = source / name
        if not (src / "SKILL.md").is_file():
            sys.exit(f"ERRO: {name} está no manifest, mas sem SKILL.md")
        target = DEST / name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(src, target, symlinks=True)
        print(f"sincronizada: {name}")

    rows = ["| Skill | Quando usar |", "|---|---|"]
    for folder in sorted(p for p in DEST.iterdir() if (p / "SKILL.md").is_file()):
        rows.append(f"| [{folder.name}](skills/{folder.name}/SKILL.md) | {description(folder)} |")
    text = README.read_text(encoding="utf-8")
    head, rest = text.split(START, 1)
    tail = rest.split(END, 1)[1]
    README.write_text(head + START + "\n" + "\n".join(rows) + "\n" + END + tail, encoding="utf-8")


if __name__ == "__main__":
    main()
