#!/usr/bin/env python3
"""TABELAS.md a partir de analise_ablacoes.json (sem modelo)."""
import json
from pathlib import Path
E = Path(__file__).resolve().parent; o = json.load(open(E / "analise_ablacoes.json"))
f = lambda x: f"{x:+.3f}".replace(".", ","); g = lambda x: f"{x:.3f}".replace(".", ",")
pf = lambda p: "<0,001" if p < 0.001 else g(p)
BN = {"emembench": "EMemBench (acurácia)", "memeye": "MemEye (EM sem viés)", "memgallery": "Mem-Gallery (F1)"}
H = "| N | A | B | Diferença | IC 95 % | V / D / E | p perm. | p Holm | p TOST | IC 95 % 2 níveis | DMD obs. | Classe |"
def row(r, lead):
    return (f"| {lead} | {r['n']} | {g(r['mean_a'])} | {g(r['mean_b'])} | {f(r['diff'])} | [{f(r['lo'])}; {f(r['hi'])}] | {r['wins']} / {r['losses']} / {r['ties']} | "
            f"{pf(r['p'])} | {pf(r['p_holm']) if 'p_holm' in r else '—'} | {pf(r['p_tost'])} | [{f(r['c_lo'])}; {f(r['c_hi'])}] ({r['k']}) | {g(r['mdd'])} | {r.get('classe','—')} |")
T = ["# Tabelas — ablações da H2 v4 (modo rag)", "", "Geradas por `analise_ablacoes.py` + `gerar_tabelas.py`. Bootstrap pareado e permutação 10 000 (semente 20261212); TOST ±0,05; IC em 2 níveis com 3 000 repetições (grupos = episódio/tarefa/cenário). "
     "Classe: positivo = A > B com p Holm < 0,05; negativo = A < B com p Holm < 0,05; equivalente = IC 95 % dentro de ±0,05; senão inconclusivo.", "",
     "## F1 — replay priorizado (A = replay_prio) contra aleatório (B = média por pergunta das sementes 0, 1, 2); Holm sobre 3", "",
     "| Benchmark " + H + " Sementes s0 / s1 / s2 |", "|---" * 14 + "|"]
for r in o["F1"]:
    s = r["seeds"]; T.append(row(r, BN[r["bench"]]) + f" {g(s['s0'])} / {g(s['s1'])} / {g(s['s2'])} |")
T += ["", f"## F2 — H1: A = v4, B = sep_off; Holm sobre 5", "",
      f"Interferência: maior Jaccard de palavras de conteúdo entre a sessão de evidência e outra sessão da mesma tarefa (texto bruto: falas e legendas oficiais). "
      f"Alta = escore ≥ mediana (MemEye {g(o['interferencia']['mediana']['memeye'])}, n = {o['interferencia']['n_alta']['memeye']}; "
      f"Mem-Gallery {g(o['interferencia']['mediana']['memgallery'])}, n = {o['interferencia']['n_alta']['memgallery']}).", "",
      "| Benchmark / subconjunto " + H, "|---" * 13 + "|"]
for r in o["F2"]: T.append(row(r, f"{BN[r['bench']]} — {r['subset']}"))
T += ["", "Secundário (sem correção):", "", "| Benchmark / subconjunto " + H, "|---" * 13 + "|"]
for r in o["F2_secundario"]: T.append(row(r, f"{BN[r['bench']]} — {r['subset']}"))
T += ["", "## F3 — retirar um componente: A = v4, B = ablação; Holm sobre 24", "", "| Ablação / benchmark " + H, "|---" * 13 + "|"]
for r in o["F3"]: T.append(row(r, f"{r['ablacao']} — {BN[r['bench']]}"))
T += ["", "Classificação geral por componente (≥ 2 benchmarks positivos e nenhum negativo): " + "; ".join(f"`{k}`: {v}" for k, v in o["F3_geral"].items()) + ".", "",
      "## Agregado por ablação (secundário; diferenças padronizadas por benchmark; meta-análise DerSimonian–Laird)", "",
      "| Contraste | Média padronizada | IC 95 % | p perm. | p Holm (família) | Meta RE | IC 95 % | p |", "|---|---|---|---|---|---|---|---|"]
for r in o["agregado"]:
    lab = "replay_prio − replay_rand" if r["ablacao"] == "replay_prio_vs_rand" else f"v4 − {r['ablacao']}"
    T.append(f"| {lab} | {f(r['z'])} | [{f(r['lo'])}; {f(r['hi'])}] | {pf(r['p'])} | {pf(r['p_holm_familia'])} | {f(r['meta'])} | [{f(r['meta_lo'])}; {f(r['meta_hi'])}] | {pf(r['meta_p'])} |")
T += ["", "## Descritivo: médias, memória, orçamento e diferença contra H3 v2 (rag)", "",
      "| Sistema | EMemBench | MemEye | Mem-Gallery | Redução de memória (E / M / G) | Chamadas de replay (E / M / G) | budget_ok | − H3: EMemBench | − H3: MemEye | − H3: Mem-Gallery |", "|---|---|---|---|---|---|---|---|---|---|"]
for r in o["descritivo"]:
    m = [r["mem_" + b] for b in ("emembench", "memeye", "memgallery")]
    vs = [r.get("vsH3_" + b) for b in ("emembench", "memeye", "memgallery")]
    vss = [f"{f(v['diff'])} [{f(v['lo'])}; {f(v['hi'])}]" if v else "—" for v in vs]
    T.append(f"| {r['sistema']} | {g(r['emembench'])} | {g(r['memeye'])} | {g(r['memgallery'])} | " + " / ".join(f"{100*x['reducao']:.1f} %" for x in m) +
             " | " + " / ".join(str(x["replay_calls"]) for x in m) + f" | {'sim' if all(x['budget_ok'] for x in m) else 'NÃO'} | " + " | ".join(vss) + " |")
(E / "TABELAS.md").write_text("\n".join(T) + "\n"); print("ok")
