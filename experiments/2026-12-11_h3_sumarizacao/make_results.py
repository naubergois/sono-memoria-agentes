#!/usr/bin/env python3
"""Builds results.md for the H3 control from */*/metrics.json here + Phase 1 metrics (baselines_zero)."""
import json
from pathlib import Path

E = Path(__file__).resolve().parent
P1 = E.parent / "2026-12-11_baselines_zero"
KEYS = ["n_caption_calls", "n_caption_cached", "caption_s", "n_consolidation_calls", "consolidation_prompt_tokens",
        "consolidation_gen_tokens", "consolidation_gen_tokens_cap", "consolidation_s", "full_tokens", "stored_tokens"]


def row(m, phase):
    d = json.loads(m.read_text())
    bench = m.parent.parent.name
    fp = d.get("memory_footprint_total") or {}
    off = d.get("offline_cost_total")
    if bench == "emembench" and d["baseline"].startswith("summ"):
        offs = [v["footprint"]["offline"] for v in d["by_difficulty"].values()]
        off = {k: offs[0].get(k, 0) for k in KEYS}  # same trajectory/timeline for every difficulty -> one offline phase
        off["stored_tokens"] = fp.get("tokens"); off["full_tokens"] = fp.get("full_context_tokens")
    strict = (d.get("extra") or {}).get("strict_all_rotations")
    return dict(bench=bench, base=d["baseline"], phase=phase, n=d["n_questions"], score=d["primary"], strict=strict,
                f1na=d.get("f1_na_aware"), lat=d.get("latency_per_question_s"), tok=fp.get("tokens"), off=off,
                wall=d.get("wall_clock_s"), mlx=d.get("peak_mlx_gb"))


rows = [row(m, "Fase 1") for m in sorted(P1.glob("*/*/metrics.json"))] + [row(m, "H3") for m in sorted(E.glob("*/*/metrics.json"))]
f = lambda x, n=3: "—" if x is None else (f"{x:.{n}f}" if isinstance(x, float) else str(x))
order = {"full_context": 0, "dense_rag": 1, "caption_only": 2, "summ_rag": 3, "summ_full": 4}
full_tok = {r["bench"]: r["tok"] for r in rows if r["base"] == "full_context"}
out = ["# Resultados — controle H3: sumarização de mesmo custo (2026-12-11)", "",
       "VLM: Qwen3-VL-4B-Instruct-4bit (MLX), decodificação gulosa. Custo: US$ 0 (tudo local). Tabela gerada por `make_results.py` a partir dos `metrics.json` desta pasta e de `../2026-12-11_baselines_zero`. Orçamento definido em `ORCAMENTO.md`.", "",
       "| Benchmark | Baseline | Fase | N | Score primário | Strict (MemEye) | s/pergunta | Tokens guardados | Redução vs full | Chamadas offline (legenda + consolidação) | Tokens gerados na consolidação (teto) | s offline (legenda + consolidação) | Pico MLX (GB) |",
       "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in sorted(rows, key=lambda r: (r["bench"], order.get(r["base"], 9))):
    red = (1 - r["tok"] / full_tok[r["bench"]]) if r["tok"] and full_tok.get(r["bench"]) else None
    o = r["off"]
    oc = f"{o['n_caption_calls']} + {o['n_consolidation_calls']}" if o else "—"
    og = f"{o['consolidation_gen_tokens']} ({o['consolidation_gen_tokens_cap']})" if o else "—"
    os_ = f"{o['caption_s']:.0f} + {o['consolidation_s']:.0f}" if o else "—"
    out.append(f"| {r['bench']} | {r['base']} | {r['phase']} | {r['n']} | {f(r['score'])} | {f(r['strict'])} | {f(r['lat'],2)} | {f(r['tok'])} | {('—' if red is None else f'{100*red:.1f} %')} | {oc} | {og} | {os_} | {f(r['mlx'],2)} |")
out += ["", "Mem-Gallery: F1 (fórmula oficial). MemEye: EM de múltipla escolha com viés removido (média de 4 rotações); strict = todas as rotações certas. EMemBench: acc oficial (`eval_score.py`).",
        "Nos `summ_*`, o tempo offline de legenda vem do cache: é o tempo medido quando cada legenda foi gerada, na Fase 1 ou nesta rodada. No EMemBench, as duas dificuldades usam a mesma trajetória e a mesma linha do tempo, então a fase offline é uma só (a segunda dificuldade reaproveita o cache). O custo aparece uma vez."]
(E / "results.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
