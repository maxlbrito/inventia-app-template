#!/usr/bin/env python3
"""Documentação viva — gera um manual de usuário por Epic (Epic + BDD + screenshots).

Combina a descrição do Epic (GitLab API) + os cenários do `.feature` + os screenshots do
Playwright em `docs/manual/<slug>.md` com **frontmatter** (insumo da KB `inventia-knowledge`)
e links diretos (Epic · BDD · screenshot · versão). ESQUELETO: a ingestão/embed na KB e o
comentário de volta no Epic ficam como TODO.

Uso:
  GITLAB_TOKEN=... python3 scripts/gen_user_docs.py \
      --group invent-software/invent-apps-2/squad-fiscal --epic 42 --app spedfiscal \
      --feature 'tests/features/epic-42-*.feature' --shots playwright-report/screenshots --version v1.2.0
"""
import argparse
import glob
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", required=True)
    ap.add_argument("--epic", required=True, type=int)
    ap.add_argument("--app", required=True)
    ap.add_argument("--feature", required=True, help="glob dos .feature do Epic")
    ap.add_argument("--shots", default="", help="dir dos screenshots do Playwright")
    ap.add_argument("--version", default="")
    ap.add_argument("--out", default="docs/manual")
    a = ap.parse_args()

    epic = get(f"/groups/{urllib.parse.quote(a.group, safe='')}/epics/{a.epic}")
    feats = sorted(glob.glob(a.feature))
    feature_txt = "\n".join(open(f, encoding="utf-8").read() for f in feats)
    cenarios = re.findall(r"(?:Scenario|Cenário):\s*(.+)", feature_txt)
    shots = sorted(glob.glob(os.path.join(a.shots, "*"))) if a.shots else []
    desc = (epic.get("description", "") or "").split("```")[0].strip()  # "O que faz" (antes do BDD)

    os.makedirs(a.out, exist_ok=True)
    slug = re.sub(r"[^\w-]+", "-", epic.get("title", "epic").lower()).strip("-")[:60] or "epic"
    path = os.path.join(a.out, f"{slug}.md")
    fm = (
        "---\n"
        f"app: {a.app}\nepic_iid: {a.epic}\nversion: {a.version}\n"
        f"bdd_feature: {','.join(feats)}\n"
        f"screenshots: {','.join(os.path.basename(s) for s in shots)}\n"
        f"source_url: {epic.get('web_url', '')}\nvisibility: account\n"
        "---\n\n"
    )
    out = [fm, f"# {epic.get('title', '')}\n", "## O que faz\n", desc or "_(preencher a partir do RF do Epic)_", "\n## Como usar\n"]
    out += [f"- {c.strip()}" for c in cenarios] or ["- _(sem cenários — refine o BDD do Epic)_"]
    if shots:
        out.append("\n## Telas\n")
        out += [f"![{os.path.basename(s)}]({s})" for s in shots]
    out.append(f"\n---\n🔗 **Epic:** {epic.get('web_url', '')} · **BDD:** `{','.join(feats)}` · **versão:** {a.version}\n")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(f"[ok] {path}")
    print("TODO: ingerir na KB inventia-knowledge (chunk+embed) + comentar o link do manual no Epic.")


if __name__ == "__main__":
    main()
