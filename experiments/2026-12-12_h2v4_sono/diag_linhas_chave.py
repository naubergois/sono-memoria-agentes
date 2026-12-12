#!/usr/bin/env python3
"""Sem geração: fração de episódios sem linha-chave no texto da nota (linhas inteiras cortadas pelo teto)."""
import json, re, glob
from pathlib import Path
E = Path(__file__).resolve().parent; V2 = E.parent / "2026-12-12_h2v2_sono"; V3 = E.parent / "2026-12-12_h2v3_sono"

def stats(p):
    d = json.load(open(p)); n_units = n_missing = 0; small = []
    for n in d["notes"]:
        lines = n["text"].split("\n")
        keyed = set()
        for ln in lines[1:]:
            m = re.match(r"- \[([^\]|]+?)(?:\s*\|[^\]]*)?\]", ln)
            if m: keyed.add(m.group(1).strip())
        miss = [u for u in n["units"] if u not in keyed]
        n_units += len(n["units"]); n_missing += len(miss)
        small.append((len(n["units"]), len(miss)))
    return n_units, n_missing, small

print("versão | benchmark | rodada | episódios | sem linha-chave | % | notas com algum episódio sem linha | episódios sem linha em notas de ≤4 episódios")
for ver, root in [("H2 v2", V2), ("H2 v3", V3), ("H2 v4", E)]:
    for b in ["emembench", "memeye", "memgallery"]:
        for run in ["sleep_rag", "sleep_rag_label"]:
            d = root / b / run
            files = sorted(d.glob("notes/*.json")) + sorted(d.glob("notes_dif*.json"))
            if not files: continue
            U = M = P = PN = S = SM = 0
            for f in files:
                u, m, sm = stats(f); U += u; M += m; P += len(sm); PN += sum(1 for x in sm if x[1])
                for a, bb in sm:
                    if a <= 4: S += a; SM += bb
            print(f"{ver} | {b} | {run} | {U} | {M} | {100*M/max(1,U):.1f} % | {PN}/{P} | {SM}/{S}")
