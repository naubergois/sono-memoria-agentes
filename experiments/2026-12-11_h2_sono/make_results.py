#!/usr/bin/env python3
"""results.md for H2 (sleep cycle) vs H3 v2 vs Phase 1. Reduction/cap vs T_full = Phase 1 full-context tokens."""
import json
import math
from pathlib import Path

E = Path(__file__).resolve().parent
X = E.parent
P1, H3 = X / "2026-12-11_baselines_zero", X / "2026-12-11_h3_sumarizacao"


def load(m, phase):
    d = json.loads(m.read_text())
    bench = m.parent.parent.name
    fp = d.get("memory_footprint_total") or {}
    off = d.get("offline_cost_total")
    if bench == "emembench" and m.parent.name.startswith(("summ", "sleep")):
        off = [v["footprint"]["offline"] for v in d["by_difficulty"].values()][0]
    elif off is not None:
        off = dict(off)
        for k in ("n_notes_trimmed", "n_replay_calls", "n_prototype_calls", "n_lines_pruned"):
            off[k] = sum((t.get("offline") or {}).get(k, 0) for t in d.get("per_task", {}).values())
    return dict(bench=bench, base=m.parent.name, phase=phase, n=d["n_questions"], score=d["primary"],
                strict=(d.get("extra") or {}).get("strict_all_rotations"), lat=d.get("latency_per_question_s"),
                tok=fp.get("tokens"), off=off)


rows = [load(m, "Fase 1") for m in sorted(P1.glob("*/*/metrics.json"))]
rows += [load(m, "H3 v2") for m in sorted(H3.glob("*/*/metrics.json")) if m.parent.parent.name in ("emembench", "memeye")]
rows += [load(m, "H3 v2 (= v1)") for m in sorted((H3 / "v1").glob("memgallery/*/metrics.json"))]
rows += [load(m, "H2") for m in sorted(E.glob("*/*/metrics.json"))]
full_tok = {r["bench"]: r["tok"] for r in rows if r["base"] == "full_context"}
f = lambda x, n=3: "—" if x is None else (f"{x:.{n}f}" if isinstance(x, float) else str(x))
order = {"full_context": 0, "dense_rag": 1, "caption_only": 2, "summ_rag": 3, "sleep_rag": 4, "sleep_rag_uniform": 5,
         "summ_full": 6, "sleep_full": 7}
bo = {"emembench": 0, "memeye": 1, "memgallery": 2}
out = ["# Resultados — H2 (ciclo de sono) vs H3 v2 vs Fase 1 (2026-12-11)", "",
       "VLM: Qwen3-VL-4B-Instruct-4bit (MLX), decodificação gulosa. Custo: US$ 0 (tudo local). Gerado por `make_results.py`. "
       "Orçamento: `../2026-12-11_h3_sumarizacao/ORCAMENTO.md` (v2). T_full = tokens da memória de contexto completo da Fase 1.", "",
       "| Benchmark | Execução | Fase | N | Score primário | Strict (MemEye) | s/pergunta | Tokens guardados | Redução vs T_full | ≤ ⌊0,6·T_full⌋? | Chamadas offline (legenda + consolidação) | Protótipos + replay | Tokens gerados (teto) | s offline (legenda + consolidação) | Notas cortadas | Linhas podadas |",
       "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in sorted(rows, key=lambda r: (bo[r["bench"]], order.get(r["base"], 9), r["phase"])):
    T = full_tok[r["bench"]]
    red = (1 - r["tok"] / T) if r["tok"] else None
    ok = ("sim" if r["tok"] <= math.floor(0.6 * T) else "**não**") if r["base"].startswith(("summ", "sleep")) else "—"
    o = r["off"]
    oc = f"{o['n_caption_calls']} + {o['n_consolidation_calls']}" if o else "—"
    pr = f"{o.get('n_prototype_calls', 0)} + {o.get('n_replay_calls', 0)}" if o and "n_prototype_calls" in o else "—"
    og = f"{o['consolidation_gen_tokens']} ({o['consolidation_gen_tokens_cap']})" if o else "—"
    os_ = f"{o['caption_s']:.0f} + {o['consolidation_s']:.0f}" if o else "—"
    tr = str(o.get("n_notes_trimmed", "—")) if o else "—"
    lp = str(o.get("n_lines_pruned", "—")) if o else "—"
    out.append(f"| {r['bench']} | {r['base']} | {r['phase']} | {r['n']} | {f(r['score'])} | {f(r['strict'])} | {f(r['lat'],2)} | {f(r['tok'])} | {('—' if red is None else f'{100*red:.1f} %')} | {ok} | {oc} | {pr} | {og} | {os_} | {tr} | {lp} |")
out += ["", "Mem-Gallery: F1 (fórmula oficial). MemEye: EM de múltipla escolha com viés removido (4 rotações); strict = todas certas. EMemBench: acc oficial.",
        "Na H2 os tempos de consolidação são reais desta rodada; os de legenda vêm do cache (tempo medido na geração original). `sleep_rag_uniform` = ablação sem priorização (pesos uniformes, replay uniforme semeado)."]
(E / "results.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
