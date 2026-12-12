#!/usr/bin/env python3
"""Builds results.md for the H3 control (v2 = current rule, headers inside the 0.6 cap).

Sources: v2 runs in {emembench,memeye}/*/metrics.json, Mem-Gallery from v1/memgallery (not rerun: already within the
v2 rule), v1 runs in v1/*/*/metrics.json, Phase 1 in ../2026-12-11_baselines_zero.
Reduction and cap checks use T_full = Phase 1 full-context stored tokens of the same benchmark.
"""
import json
import math
from pathlib import Path

E = Path(__file__).resolve().parent
P1 = E.parent / "2026-12-11_baselines_zero"


def load(m, phase):
    d = json.loads(m.read_text())
    bench = m.parent.parent.name
    fp = d.get("memory_footprint_total") or {}
    off = d.get("offline_cost_total")
    if off is not None and bench != "emembench":
        off = dict(off)
        off["n_notes_trimmed"] = sum((t.get("offline") or {}).get("n_notes_trimmed", 0) for t in d.get("per_task", {}).values())
    if bench == "emembench" and d["baseline"].startswith("summ"):
        off = [v["footprint"]["offline"] for v in d["by_difficulty"].values()][0]
    return dict(bench=bench, base=d["baseline"], phase=phase, n=d["n_questions"], score=d["primary"],
                strict=(d.get("extra") or {}).get("strict_all_rotations"), lat=d.get("latency_per_question_s"),
                tok=fp.get("tokens"), off=off, mlx=d.get("peak_mlx_gb"))


p1 = [load(m, "Fase 1") for m in sorted(P1.glob("*/*/metrics.json"))]
v1 = [load(m, "H3 v1") for m in sorted((E / "v1").glob("*/*/metrics.json"))]
v2 = [load(m, "H3 v2") for m in sorted(E.glob("*/*/metrics.json")) if m.parent.parent.name in ("emembench", "memeye")]
v2 += [dict(r, phase="H3 v2 (= v1)") for r in v1 if r["bench"] == "memgallery"]
full_tok = {r["bench"]: r["tok"] for r in p1 if r["base"] == "full_context"}
f = lambda x, n=3: "—" if x is None else (f"{x:.{n}f}" if isinstance(x, float) else str(x))
order = {"full_context": 0, "dense_rag": 1, "caption_only": 2, "summ_rag": 3, "summ_full": 4}
bo = {"emembench": 0, "memeye": 1, "memgallery": 2}

out = ["# Resultados — controle H3 v2: teto de 0,6 incluindo os cabeçalhos das notas (2026-12-11)", "",
       "VLM: Qwen3-VL-4B-Instruct-4bit (MLX), decodificação gulosa. Custo: US$ 0 (tudo local). Tabela gerada por `make_results.py`. "
       "Regra v2 em `ORCAMENTO.md`: memória guardada, **incluindo os cabeçalhos**, ≤ ⌊0,6·T_full⌋, com T_full = tokens da memória do contexto completo da Fase 1. "
       "Resultados v1 arquivados em `v1/`. O Mem-Gallery não foi reexecutado: o v1 já cumpre a regra v2.", "",
       "| Benchmark | Baseline | Versão | N | Score primário | Strict (MemEye) | s/pergunta | Tokens guardados | T_full (Fase 1) | Redução vs T_full | ≤ ⌊0,6·T_full⌋? | Chamadas offline (legenda + consolidação) | Tokens gerados na consolidação (teto) | s offline (legenda + consolidação) | Notas cortadas |",
       "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in sorted(p1 + v1 + v2, key=lambda r: (bo[r["bench"]], order.get(r["base"], 9), r["phase"])):
    T = full_tok[r["bench"]]
    red = (1 - r["tok"] / T) if r["tok"] else None
    ok = "—"
    if r["base"].startswith("summ"):
        ok = "sim" if r["tok"] <= math.floor(0.6 * T) else "**não**"
    o = r["off"]
    oc = f"{o['n_caption_calls']} + {o['n_consolidation_calls']}" if o else "—"
    og = f"{o['consolidation_gen_tokens']} ({o['consolidation_gen_tokens_cap']})" if o else "—"
    os_ = f"{o['caption_s']:.0f} + {o['consolidation_s']:.0f}" if o else "—"
    tr = str(o.get("n_notes_trimmed", "—")) if o else "—"
    out.append(f"| {r['bench']} | {r['base']} | {r['phase']} | {r['n']} | {f(r['score'])} | {f(r['strict'])} | {f(r['lat'],2)} | {f(r['tok'])} | {T} | {('—' if red is None else f'{100*red:.1f} %')} | {ok} | {oc} | {og} | {os_} | {tr} |")
out += ["", "Mem-Gallery: F1 (fórmula oficial). MemEye: EM de múltipla escolha com viés removido (média de 4 rotações); strict = todas as rotações certas. EMemBench: acc oficial (`eval_score.py`).",
        "Tempo offline de legenda: vem do cache (tempo medido quando cada legenda foi gerada). No EMemBench as duas dificuldades usam a mesma trajetória, então a fase offline é uma só."]
(E / "results.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
