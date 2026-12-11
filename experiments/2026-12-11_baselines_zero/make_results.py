#!/usr/bin/env python3
"""Builds results.md from */*/metrics.json in this experiment folder."""
import json
from pathlib import Path

E = Path(__file__).resolve().parent
rows = []
for m in sorted(E.glob("*/*/metrics.json")):
    d = json.loads(m.read_text())
    fp = d.get("memory_footprint_total") or {}
    rows.append(dict(bench=m.parent.parent.name, base=d["baseline"], n=d["n_questions"], calls=d.get("n_vlm_calls"),
                     metric=d["primary_metric"], score=d["primary"], items=fp.get("items"), images=fp.get("images"),
                     mb=(fp.get("bytes") or 0) / 1e6, tok=fp.get("tokens"), ptok=d.get("mean_prompt_tokens_per_call"),
                     lat=d.get("latency_per_question_s"), wall=d.get("wall_clock_s"), rss=d.get("peak_rss_gb"),
                     mlx=d.get("peak_mlx_gb"), cost=d.get("cost_usd")))
f = lambda x, n=3: "—" if x is None else (f"{x:.{n}f}" if isinstance(x, float) else str(x))
out = ["# Resultados — baselines zero (2026-12-11)", "",
       "VLM: Qwen3-VL-4B-Instruct-4bit (MLX), temperatura 0. Custo: US$ 0 (local). Números gerados por `make_results.py` a partir de `*/*/metrics.json`.", "",
       "| Benchmark | Baseline | N perguntas | Chamadas VLM | Métrica | Score | Itens | Imagens guardadas | Memória (MB) | Tokens da memória inteira | Tokens de prompt/chamada | Latência/pergunta (s) | Parede (s) | Pico RSS (GB) | Pico MLX (GB) | Custo (US$) |",
       "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    out.append(f"| {r['bench']} | {r['base']} | {r['n']} | {f(r['calls'])} | {r['metric']} | {f(r['score'])} | {f(r['items'])} | {f(r['images'])} | {f(r['mb'],2)} | {f(r['tok'])} | {f(r['ptok'],0)} | {f(r['lat'],1)} | {f(r['wall'],0)} | {f(r['rss'],2)} | {f(r['mlx'],2)} | {f(r['cost'],2)} |")
(E / "results.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
