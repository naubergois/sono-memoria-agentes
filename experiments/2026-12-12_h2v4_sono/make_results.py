#!/usr/bin/env python3
"""results.md: H2 v2 vs H2 v1 vs H3 v2 vs Fase 1. Só lê artefatos (sem geração).
Redução vs T_full = tokens da memória de contexto completo da Fase 1. Diagnósticos (ids de imagem, cobertura da evidência,
ações no EMemBench) recalculados com a mesma função para todos os sistemas."""
import json, math, re
from pathlib import Path

E = Path(__file__).resolve().parent
X = E.parent
P1, H3, H2 = X / "2026-12-11_baselines_zero", X / "2026-12-11_h3_sumarizacao", X / "2026-12-11_h2_sono"
V2 = X / "2026-12-12_h2v2_sono"
V3 = X / "2026-12-12_h2v3_sono"
AN = H2 / "analise"
STOP = set("the a an of in on at to and or is are was were be it its this that with for from by as which what who where when how did does do there their they he she his her you your i my we our not no yes".split())
ACTS = ["MOVE_LEFT", "MOVE_RIGHT", "MOVE_UP", "MOVE_DOWN", "DO", "NOOP", "SLEEP"]


def toks(s): return [w for w in re.findall(r"[\w']+", str(s).lower()) if w not in STOP and len(w) > 1]


def cov(need, text):
    need = set(toks(need))
    return None if not need else len(need & set(toks(text))) / len(need)


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def load(m, phase):
    d = json.loads(m.read_text())
    bench = m.parent.parent.name
    fp = d.get("memory_footprint_total") or {}
    off, okb, key = d.get("offline_cost_total"), d.get("budget_ok_all_tasks"), None
    if bench == "emembench" and m.parent.name.startswith(("summ", "sleep")):
        offs = [v["footprint"]["offline"] for v in d["by_difficulty"].values()]
        off = offs[0]; okb = all(o.get("budget_ok", True) for o in offs); key = off.get("key_tokens")
    elif off is not None:
        off = dict(off)
        pt = d.get("per_task", {}).values()
        for k in ("n_notes_trimmed", "n_replay_calls", "n_prototype_calls", "n_lines_pruned", "h3_calls_budget", "h3_gen_tokens_budget"):
            off[k] = sum((t.get("offline") or {}).get(k, 0) for t in pt)
        if all("key_tokens" in (t.get("offline") or {}) for t in pt):
            key = sum(t["offline"]["key_tokens"] for t in pt)
    preds = [json.loads(l) for l in open(m.parent / "predictions.jsonl")]
    r = dict(bench=bench, base=m.parent.name, phase=phase, n=d["n_questions"], score=d["primary"], dir=m.parent,
             strict=(d.get("extra") or {}).get("strict_all_rotations"), lat=d.get("latency_per_question_s"),
             tok=fp.get("tokens"), off=off, budget_ok=okb, key=key, preds=preds)
    if bench == "emembench":
        na = [p for p in preds if str(p["gt"]).strip().lower().startswith("not answerable")]
        fa = [p for p in preds if p not in na]
        r.update(acc_na=mean([p["score"] for p in na]), acc_fact=mean([p["score"] for p in fa]), n_na=len(na), n_fact=len(fa),
                 pred_na=sum(str(p["pred"]).strip().lower().startswith("not answerable") for p in preds))
    return r


rows = [load(m, "Fase 1") for m in sorted(P1.glob("*/*/metrics.json"))]
rows += [load(m, "H3 v2") for m in sorted(H3.glob("*/*/metrics.json")) if m.parent.parent.name in ("emembench", "memeye")]
rows += [load(m, "H3 v2 (= v1)") for m in sorted((H3 / "v1").glob("memgallery/*/metrics.json"))]
rows += [load(m, "H2 v1") for m in sorted(H2.glob("*/*/metrics.json"))]
rows += [load(m, "H2 v2") for m in sorted(V2.glob("*/*/metrics.json")) if m.parent.name in ("sleep_rag", "sleep_full")]
rows += [load(m, "H2 v3") for m in sorted(V3.glob("*/*/metrics.json"))]
rows += [load(m, "H2 v4") for m in sorted(E.glob("*/*/metrics.json"))]
full_tok = {r["bench"]: r["tok"] for r in rows if r["base"] == "full_context"}
h3ref = {(r["bench"], r["base"].replace("summ", "sleep")): r for r in rows if r["phase"].startswith("H3")}

# ---------- diagnósticos ----------
feat = json.load(open(AN / "features.json"))
qas = {}  # (bench, task, qa_index) -> clue list
for f in feat:
    qas[(f["bench"], f["task"], f["qa_index"])] = f["clue"]
oldn = {}
for p in (AN / "notes").glob("mem*__*.json"):
    b, t = p.stem.split("__"); oldn[(b, t)] = json.load(open(p))


def diag(bench, store_of, retrieved=None):
    """store_of(task) -> lista de notas {text, units}. Retorna retenção de id de imagem, cobertura da evidência, evidência no contexto."""
    img_tot = img_keep = 0; evc = []; inctx = []
    for (b, t), N in oldn.items():
        if b != bench: continue
        st = store_of(t)
        if st is None: return None
        units = {u["uid"]: u for u in N["units"]}
        for u in N["units"]:
            ids = re.findall(r"image_id: (\S+)", u["rendered"])
            if not ids: continue
            img_tot += 1
            img_keep += any(u["uid"] in n["units"] and any(i in n["text"] for i in ids) for n in st)
        alltxt = "\n".join(n["text"] for n in st)
        for (b2, t2, qi), clue in qas.items():
            if b2 != bench or t2 != t: continue
            evc.append(cov("\n".join(units[c]["rendered"] for c in clue if c in units), alltxt))
            if retrieved is not None and (t, qi) in retrieved and clue:
                inctx.append(float(any(set(st[i]["units"]) & set(clue) for i in retrieved[(t, qi)])))
    return dict(img=(img_keep, img_tot), ev=mean(evc), inctx=mean(inctx) if inctx else None)


def retr(r):
    if not r["base"].startswith(("summ_rag", "sleep_rag")): return None
    return {(p["task"], p["qa_index"]): p["context"]["retrieved"] for p in r["preds"]}


def v2_store(r):
    def f(t):
        p = r["dir"] / "notes" / f"{t}.json"
        return json.load(open(p))["notes"] if p.exists() else None
    return f


em_old = json.load(open(AN / "notes" / "emembench.json"))


def acts(notes):
    txt = "\n".join(n["text"] for n in notes)
    return {a: len(re.findall(rf"\b{a}\b", txt)) for a in ACTS[:4]}


def em_step_cov(notes, units):
    """fração de passos t=k cuja ação aparece numa nota que contém o passo."""
    hit = tot = 0
    for u in units:
        m = re.search(r"action=([A-Z_]+)", u.get("rendered") or u.get("text", ""))
        if not m: continue
        tot += 1
        hit += any(u["uid"] in n["units"] and m.group(1) in n["text"] for n in notes)
    return hit / tot if tot else None


for r in rows:
    r["diag"] = None
    if r["bench"] == "emembench" and r["phase"] != "Fase 1":
        if r["phase"] in ("H2 v2", "H2 v3", "H2 v4"):
            cands = [json.load(open(p)) for p in sorted(r["dir"].glob("notes_dif*.json"))]
            dd = next((c for c in cands if len(c["units"]) == len(em_old["units"])), cands[0] if cands else None)
            if dd: r["diag"] = dict(acts=acts(dd["notes"]), stepcov=em_step_cov(dd["notes"], dd["units"]))
            if dd and r["base"].startswith("sleep_rag"):   # step-N questions: note holding t=N in the top-3
                nd = {int(re.search(r"dif(-?\d+)", p.name).group(1)): json.load(open(p))["notes"] for p in r["dir"].glob("notes_dif*.json")}
                hit = []
                for pr in r["preds"]:
                    mm = re.search(r"\bstep (\d+)", pr["question"])
                    if not mm or pr["difficulty"] not in nd: continue
                    ns = nd[pr["difficulty"]]
                    hit.append(any(f"t={mm.group(1)}" in ns[i]["units"] for i in pr["context"]["retrieved"]))
                r["diag"]["stephit"] = (sum(hit) / len(hit), len(hit)) if hit else None
        elif r["base"].endswith(("rag", "full")):
            k = "h3" if r["phase"].startswith("H3") else "h2"
            r["diag"] = dict(acts=acts(em_old[k]), stepcov=em_step_cov(em_old[k], em_old["units"]))
    elif r["bench"] in ("memeye", "memgallery") and r["phase"] != "Fase 1":
        if r["phase"] in ("H2 v2", "H2 v3", "H2 v4"):
            r["diag"] = diag(r["bench"], v2_store(r), retr(r))
        else:
            k = "h3" if r["phase"].startswith("H3") else "h2"
            r["diag"] = diag(r["bench"], lambda t, k=k, b=r["bench"]: oldn[(b, t)][k], retr(r))

# ---------- tabela ----------
f = lambda x, n=3: "—" if x is None else (f"{x:.{n}f}" if isinstance(x, float) else str(x))
order = {"full_context": 0, "dense_rag": 1, "caption_only": 2, "summ_rag": 3, "sleep_rag": 4, "sleep_rag_label": 5,
         "sleep_rag_defaultprompt": 6, "sleep_rag_uniform": 7, "summ_full": 8, "sleep_full": 9}
bo = {"emembench": 0, "memeye": 1, "memgallery": 2}
rows.sort(key=lambda r: (bo[r["bench"]], order.get(r["base"], 99), r["phase"]))
out = ["# Resultados — H2 v4 (linhas-chave v2 encurtadas antes de cortar + reforço de id + BM25 condicional) vs H2 v3 vs H2 v2 vs H2 v1 vs H3 v2 vs Fase 1 (2026-12-12)", "",
       "VLM: Qwen3-VL-4B-Instruct-4bit (MLX), decodificação gulosa, local (US$ 0). Gerado por `make_results.py`. "
       "Orçamento: `../2026-12-11_h3_sumarizacao/ORCAMENTO.md` v2 / PROTOCOLO 4b. T_full = tokens da memória de contexto completo da Fase 1.", "",
       "## Placar", "",
       "| Benchmark | Execução | Fase | N | Score primário | Strict (MemEye) | EMem factual | EMem not-answerable | s/pergunta | Tokens guardados | Redução vs T_full |",
       "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    T = full_tok[r["bench"]]; red = (1 - r["tok"] / T) if r["tok"] else None
    out.append(f"| {r['bench']} | {r['base']} | {r['phase']} | {r['n']} | {f(r['score'])} | {f(r['strict'])} | "
               f"{f(r.get('acc_fact'))} | {f(r.get('acc_na'))} | {f(r['lat'],2)} | {f(r['tok'])} | {('—' if red is None else f'{100*red:.1f} %')} |")
out += ["", "Mem-Gallery: F1 (fórmula oficial). MemEye: EM de múltipla escolha com viés removido (4 rotações); strict = todas certas. "
        "EMemBench: acc oficial; factual = ouro com resposta (n=%s), not-answerable = ouro \"not answerable\" (n=%s)."
        % (next((r["n_fact"] for r in rows if "n_fact" in r), "—"), next((r["n_na"] for r in rows if "n_na" in r), "—")), "",
        "## Conformidade de orçamento (H2 v2/v3/v4 contra a referência H3 do mesmo benchmark/variante)", "",
        "| Benchmark | Execução | Fase | Tokens guardados ≤ ⌊0,6·T_full⌋ | Chamadas de legenda (= H3) | Chamadas de consolidação ≤ H3 | Tokens gerados (teto) ≤ teto H3 | budget_ok (assert) | Tokens de linhas-chave | Protótipos + replay |",
        "|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    if not r["base"].startswith("sleep") or r["off"] is None: continue
    T = full_tok[r["bench"]]; o = r["off"]
    ref = h3ref.get((r["bench"], "sleep_rag" if r["base"].startswith("sleep_rag") else "sleep_full"))
    ro = ref["off"] if ref else None
    cap_ok = f"{r['tok']} ≤ {math.floor(0.6*T)} " + ("sim" if r["tok"] <= math.floor(0.6 * T) else "**não**")
    cc = f"{o['n_caption_calls']} / {ro['n_caption_calls']} " + ("sim" if ro and o["n_caption_calls"] == ro["n_caption_calls"] else "**não**") if ro else "—"
    nc = f"{o['n_consolidation_calls']} ≤ {ro['n_consolidation_calls']} " + ("sim" if o["n_consolidation_calls"] <= ro["n_consolidation_calls"] else "**não**") if ro else "—"
    gc = f"{o['consolidation_gen_tokens_cap']} ≤ {ro['consolidation_gen_tokens_cap']} " + ("sim" if o["consolidation_gen_tokens_cap"] <= ro["consolidation_gen_tokens_cap"] else "**não**") if ro else "—"
    out.append(f"| {r['bench']} | {r['base']} | {r['phase']} | {cap_ok} | {cc} | {nc} | {gc} | {r['budget_ok']} | {f(r['key'])} | "
               f"{o.get('n_prototype_calls','—')} + {o.get('n_replay_calls','—')} |")
out += ["", "Orçamento de consulta: mesmas 3 notas recuperadas (rag) ou todas as notas (full), contexto de 16k; vizinho da mesma sessão só muda os candidatos, não o número de notas.", "",
        "## Diagnósticos de memória", "",
        "| Benchmark | Execução | Fase | Rodadas com imagem cujo id ficou na nota | Cobertura média da evidência (todas as notas) | Nota de evidência no contexto (rag, só perguntas com pista) |",
        "|---|---|---|---|---|---|"]
for r in rows:
    d = r["diag"]
    if not d or r["bench"] == "emembench": continue
    k, t = d["img"]; print("DBG", r["bench"], r["base"], r["phase"], d) if not t else None
    if not t: continue
    out.append(f"| {r['bench']} | {r['base']} | {r['phase']} | {k}/{t} ({100*k/t:.0f} %) | {f(d['ev'])} | {f(d['inctx'])} |")
out += ["", "| EMemBench | Execução | Fase | Passos cuja ação está numa nota que contém o passo | MOVE_LEFT / RIGHT / UP / DOWN nas notas | Respostas \"not answerable\" | Perguntas \"step N\": nota com o passo no top-3 |",
        "|---|---|---|---|---|---|---|"]
for r in rows:
    d = r["diag"]
    if not d or r["bench"] != "emembench": continue
    a = d["acts"]
    out.append(f"| emembench | {r['base']} | {r['phase']} | {f(d['stepcov'])} | {a['MOVE_LEFT']} / {a['MOVE_RIGHT']} / {a['MOVE_UP']} / {a['MOVE_DOWN']} | {r.get('pred_na')} | "
               + (f"{d['stephit'][0]:.3f} (n={d['stephit'][1]})" if d.get('stephit') else "—") + " |")
out += ["", "Diagnósticos: retenção de id = rodada com `image_id` cuja nota (alguma que a contém) traz o id literal; cobertura = fração dos tokens de conteúdo das rodadas-pista (`clue`) presentes no texto de todas as notas (aproximação léxica, mesma função de `analise/features.py`); nota de evidência no contexto é calculada só sobre as perguntas com rodada-pista anotada (`clue` não vazio): 35 das 40 do Mem-Gallery e 32 do MemEye. Incluir as 5 sem pista no denominador daria 0,750 para a H2 v1 e 0,700 para a H3, os números do relatório anterior; EMemBench = dificuldade com os mesmos 197 passos da análise de erros (H2 v1/H3 reconstruídos em `analise/notes`)."]
# ---------- BM25 condicional (v4)
out += ["", "## Perguntas que ligaram o BM25 (H2 v4, rag)", "",
        "| Benchmark | Perguntas | BM25 ligado | por id citado | só por termo raro | Score com BM25 | Score sem BM25 | Mesmas perguntas na v2: com / sem |",
        "|---|---|---|---|---|---|---|---|"]
v2rag = {r["bench"]: r for r in rows if r["phase"] == "H2 v2" and r["base"] == "sleep_rag"}
for r in rows:
    if r["phase"] != "H2 v4" or r["base"] != "sleep_rag": continue
    sc = (lambda p: p["score"]) if r["bench"] == "emembench" else ((lambda p: p["em"]) if r["bench"] == "memeye" else (lambda p: p["f1"]))
    key = (lambda p: (p["id"], p["difficulty"])) if r["bench"] == "emembench" else (lambda p: (p["task"], p["qa_index"]))
    on = [p for p in r["preds"] if (p["context"].get("bm25") or {}).get("on")]
    off = [p for p in r["preds"] if p not in on]
    cit = sum(1 for p in on if p["context"]["bm25"]["cited"])
    o2 = {key(p): sc(p) for p in v2rag[r["bench"]]["preds"]} if r["bench"] in v2rag else {}
    m2 = lambda ps: mean([o2.get(key(p)) for p in ps])
    out.append(f"| {r['bench']} | {len(r['preds'])} | {len(on)} | {cit} | {len(on) - cit} | {f(mean([sc(p) for p in on]))} | "
               f"{f(mean([sc(p) for p in off]))} | {f(m2(on))} / {f(m2(off))} |")
ex = [(r["bench"], p["question"][:90], p["context"]["bm25"]) for r in rows if r["phase"] == "H2 v4" and r["base"] == "sleep_rag"
      for p in r["preds"] if (p["context"].get("bm25") or {}).get("on")]
out += ["", "Lista completa das perguntas com BM25 ligado e os termos que dispararam: `bm25_perguntas.json`."]
json.dump([dict(bench=b, question=q, **t) for b, q, t in ex], open(E / "bm25_perguntas.json", "w"), ensure_ascii=False, indent=1)
(E / "results.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
