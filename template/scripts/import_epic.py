#!/usr/bin/env python3
"""Spec handoff — materializa o BDD de um Epic do GitLab em tests/features/<slug>.feature.

Lê a descrição do Epic (GitLab API), extrai os blocos ```gherkin``` e grava um `.feature`
tagueado com `@epic-<iid>` (rastreabilidade Epic↔código). ESQUELETO: o scaffold de step
definitions (pytest-bdd) + spec Playwright e a abertura do MR ficam como TODO / são
orquestrados pelo Claude Code.

Uso:
  GITLAB_TOKEN=... python3 scripts/import_epic.py \
      --group invent-software/invent-apps-2/squad-fiscal --epic 42 [--out tests/features]
"""
import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request

API = os.environ.get("GITLAB_API", "https://gitlab.com/api/v4")
TOKEN = os.environ.get("GITLAB_TOKEN")
if not TOKEN:
    sys.exit("ERRO: defina GITLAB_TOKEN.")


def get(path):
    r = urllib.request.Request(API + path)
    r.add_header("PRIVATE-TOKEN", TOKEN)
    return json.load(urllib.request.urlopen(r))


def slugify(s):
    s = re.sub(r"[^\w\s-]", "", s.lower())
    return re.sub(r"[\s_]+", "-", s).strip("-")[:60] or "epic"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", required=True, help="full path do grupo/squad")
    ap.add_argument("--epic", required=True, type=int, help="iid do Epic")
    ap.add_argument("--out", default="tests/features")
    a = ap.parse_args()

    epic = get(f"/groups/{urllib.parse.quote(a.group, safe='')}/epics/{a.epic}")
    title = epic.get("title", "")
    desc = epic.get("description", "") or ""
    blocks = re.findall(r"```gherkin\s*(.*?)```", desc, re.S)
    if not blocks:
        sys.exit(f"Epic &{a.epic} '{title}' sem bloco ```gherkin``` — BDD é obrigatório (refine o Epic).")

    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"epic-{a.epic}-{slugify(title)}.feature")
    header = f"# Gerado do Epic &{a.epic}: {title}\n# Fonte: {epic.get('web_url', '')}\n@epic-{a.epic}\n\n"
    open(path, "w", encoding="utf-8").write(header + "\n\n".join(b.strip() for b in blocks) + "\n")
    print(f"[ok] {path}  (tag @epic-{a.epic})")
    print(f"TODO: scaffold de step definitions (pytest-bdd) + spec Playwright; abrir MR 'Related to &{a.epic}'.")
    # TODO: detectar drift (diff com .feature existente) e gerar MR de reconciliação em vez de sobrescrever.


if __name__ == "__main__":
    main()
