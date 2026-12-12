#!/usr/bin/env python3
"""Análise sem geração: nº de notas e tamanho médio v1/v2/H3, cobertura da evidência pelo top-3, e sinais das linhas-chave."""
import json, re, glob, statistics as st
from pathlib import Path
E = Path(__file__).resolve().parent; X = E.parent
AN = X / "2026-12-11_h2_sono" / "analise"
old = {}
for p in (AN / "notes").glob("mem*__*.json"):
    b, t = p.stem.split("__"); old[(b, t)] = json.load(open(p))
feat = json.load(open(AN / "features.json"))
clue = {(f["bench"], f["task"], f["qa_index"]): f["clue"] for f in feat}
STOP = set("the a an of in on at to and or is are was were be it its this that with for from by as which what who where when how did does do there their they he she his her you your i my we our not no yes".split())
def toks(s): return set(w for w in re.findall(r"[\w']+", str(s).lower()) if w not in STOP and len(w) > 1)

def v2notes(run, t):
    p = E / run / "notes" / f"{t}.json"
    return json.load(open(p))["notes"] if p.exists() else None

def preds(p):
    return {(r["task"], r["qa_index"]): r for r in map(json.loads, open(p))} if p.exists() else {}

rows = []
for b in ["memeye", "memgallery"]:
    tasks = sorted(t for (bb, t) in old if bb == b)
    for name, get in [("H3", lambda t, b=b: old[(b, t)]["h3"]), ("H2 v1", lambda t, b=b: old[(b, t)]["h2"])] + \
                     [(f"H2 v2 {r}", lambda t, r=r, b=b: v2notes(f"{b}/{r}", t)) for r in ["sleep_rag", "sleep_rag_label"]]:
        ns = [get(t) for t in tasks]
        if any(n is None for n in ns): continue
        cnt = sum(len(n) for n in ns); tk = sum(n_["tokens"] for s in ns for n_ in s)
        eps = st.mean(len(n_["units"]) for s in ns for n_ in s)
        rows.append((b, name, cnt, tk / cnt, eps))
print("bench | sistema | nº notas | tokens/nota | episódios/nota")
for r in rows: print("%s | %s | %d | %.0f | %.1f" % r)

# retrieval coverage: v1 vs v2 rag
print("\nbench | sistema | ev-note no top3 | frac das notas-evidência no top3 | cobertura léxica evidência no contexto | ctx tokens | score médio")
for b in ["memeye", "memgallery"]:
    H3d = X / "2026-12-11_h3_sumarizacao" / ("v1" if b == "memgallery" else "") / b / "summ_rag" / "predictions.jsonl"
    for name, pp, get in [("H3", H3d, lambda t, b=b: old[(b, t)]["h3"]),
                          ("H2 v1", X / "2026-12-11_h2_sono" / b / "sleep_rag" / "predictions.jsonl", lambda t, b=b: old[(b, t)]["h2"]),
                          ("H2 v2", E / b / "sleep_rag" / "predictions.jsonl", lambda t, b=b: v2notes(f"{b}/sleep_rag", t)),
                          ("H2 v2 label", E / b / "sleep_rag_label" / "predictions.jsonl", lambda t, b=b: v2notes(f"{b}/sleep_rag_label", t))]:
        P = preds(pp); hit = []; frac = []; cov = []; ct = []; sc = []
        if not P: continue
        for (t, qi), r in P.items():
            st_ = get(t)
            if st_ is None: break
            c = set(clue.get((b, t, qi), []))
            ev = [i for i, n in enumerate(st_) if set(n["units"]) & c]
            ret = r["context"]["retrieved"]
            if ev:
                hit.append(any(set(st_[i]["units"]) & c for i in ret)); frac.append(len(set(ev) & set(ret)) / len(ev))
            units = {u["uid"]: u for u in old[(b, t)]["units"]}
            need = toks("\n".join(units[u]["rendered"] for u in c if u in units))
            ctx = toks("\n".join(st_[i]["text"] for i in ret))
            if need: cov.append(len(need & ctx) / len(need))
            ct.append(r["context"]["est_context_tokens"]); sc.append(r["em"] if b == "memeye" else r["f1"])
        m = lambda x: sum(x) / len(x) if x else float("nan")
        print("%s | %s | %.3f | %.3f | %.3f | %.0f | %.3f" % (b, name, m(hit), m(frac), m(cov), m(ct), m(sc)))

# per-question paired: evidence hit vs score, memeye rag
print("\nMemEye rag: acerto por caso (nota de evidência no contexto / fora) — v1 vs v2")
b = "memeye"
P1 = preds(X / "2026-12-11_h2_sono" / b / "sleep_rag" / "predictions.jsonl"); P2 = preds(E / b / "sleep_rag" / "predictions.jsonl")
for nm, P, get in [("v1", P1, lambda t: old[(b, t)]["h2"]), ("v2", P2, lambda t: v2notes(f"{b}/sleep_rag", t))]:
    g = {True: [], False: []}
    for (t, qi), r in P.items():
        st_ = get(t); c = set(clue.get((b, t, qi), []))
        h = any(set(st_[i]["units"]) & c for i in r["context"]["retrieved"])
        g[h].append(r["em"])
    print(nm, {k: (len(v), round(sum(v) / len(v), 3) if v else None) for k, v in g.items()})
# key-line share in v2 notes
for b in ["memeye", "memgallery"]:
    shares = []
    for p in (E / b / "sleep_rag" / "notes").glob("*.json"):
        for n in json.load(open(p))["notes"]:
            kl = [l for l in n["text"].split("\n") if l.startswith("- [")]
            shares.append(len(" ".join(kl).split()) / max(1, len(n["text"].split())))
    if shares: print(b, "fração de palavras das linhas-chave nas notas v2: %.2f" % (sum(shares) / len(shares)))

# ---------- MemEye: linhas-chave e escolhas ----------
DD = X.parent / "data/raw/memeye/data/dialog"
def keypart(n):
    ls = n["text"].split("\n"); k = [l for l in ls if l.startswith("- [") or l.startswith("# session")]
    body = [l for l in ls[1:] if l not in k]
    return "\n".join(k), "\n".join(body)
def emfull(run):
    p = run / "predictions.jsonl"
    return preds(p)
print("\nMemEye: escolhidas vs ouro — fração média de tokens da opção cobertos pelas notas do contexto; 'só linha-chave' = coberto pelas linhas-chave mas não pelo corpo")
for run, get, variant in [
    ("v1 rag", lambda t: old[("memeye", t)]["h2"], X / "2026-12-11_h2_sono/memeye/sleep_rag"),
    ("v2 rag", lambda t: v2notes("memeye/sleep_rag", t), E / "memeye/sleep_rag"),
    ("v1 full", lambda t: old[("memeye", t)]["h2"], X / "2026-12-11_h2_sono/memeye/sleep_full"),
    ("v2 full", lambda t: v2notes("memeye/sleep_rag", t), E / "memeye/sleep_full"),
    ("H3 rag", lambda t: old[("memeye", t)]["h3"], X / "2026-12-11_h3_sumarizacao/memeye/summ_rag")]:
    P = emfull(variant); res = {"gold_ctx": [], "wrong_ctx": [], "wrong_keyonly": [], "gold_keyonly": [], "em_wrong": [], "kw_share_wrong": []}
    cache = {}
    for (t, qi), r in P.items():
        st_ = get(t)
        notes = [st_[i] for i in r["context"]["retrieved"]] if "rag" in run else st_
        ctx = toks("\n".join(n["text"] for n in notes))
        if "v2" in run:
            kk = toks("\n".join(keypart(n)[0] for n in notes)); bb = toks("\n".join(keypart(n)[1] for n in notes))
        if t not in cache: cache[t] = json.load(open(DD / f"{t}.json"))["human-annotated QAs"]
        rots = cache[t][qi]["options"]
        rots = rots if isinstance(rots, list) else [rots]
        for k, c in enumerate(r["calls"]):
            rot = rots[k]; gold = toks(rot[rot["answer"]]); ch = c["choice"]
            res["gold_ctx"].append(len(gold & ctx) / len(gold) if gold else None)
            if "v2" in run and gold: res["gold_keyonly"].append(len((gold & kk) - bb) / len(gold))
            if ch != rot["answer"] and ch in rot:
                w = toks(rot[ch]); res["wrong_ctx"].append(len(w & ctx) / len(w) if w else None)
                if "v2" in run and w: res["wrong_keyonly"].append(len((w & kk) - bb) / len(w))
    m = lambda x: round(sum(v for v in x if v is not None) / max(1, len([v for v in x if v is not None])), 3)
    nwrong = sum(1 for r in P.values() for c in r["calls"] if c["em"] == 0.0)
    print(run, "| chamadas erradas", nwrong, "| cobertura ouro", m(res["gold_ctx"]), "| cobertura opção errada escolhida", m(res["wrong_ctx"]),
          "| ouro só na linha-chave", m(res["gold_keyonly"]) if res["gold_keyonly"] else "—",
          "| errada só na linha-chave", m(res["wrong_keyonly"]) if res["wrong_keyonly"] else "—")
