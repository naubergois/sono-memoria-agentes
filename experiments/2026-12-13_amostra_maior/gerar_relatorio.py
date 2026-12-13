#!/usr/bin/env python3
"""Gera TABELAS.md e RELATORIO_ETAPA.md a partir de analise_significancia.json (sem modelo)."""
import json
from pathlib import Path
E = Path(__file__).resolve().parent
o = json.load(open(E / "analise_significancia.json"))
f = lambda x, n=3: f"{x:+.{n}f}".replace(".", ",")
g = lambda x, n=3: f"{x:.{n}f}".replace(".", ",")
pf = lambda p: "<0,001" if p < 0.001 else g(p)
BN = {"emembench": "EMemBench (acurácia)", "memeye": "MemEye (EM sem viés)", "memgallery": "Mem-Gallery (F1)"}
CL = {"melhor": "**H2 v4 melhor**", "pior": "**H2 v4 pior**", "equivalente": "**equivalente** (IC 95 % dentro de ±0,05)", "inconclusivo": "inconclusivo"}

T = []
# --- verificação
T += ["## 1. Verificação dos dados e do orçamento", "",
      "Contagens (todas as execuções T1 e T2 têm `metrics.json` e `predictions.jsonl` completos, rc=0 no driver): "
      "EMemBench 650 (seed 1: 161 reaproveitadas das rodadas anteriores; seeds 2–4: 162 + 165 + 162), MemEye 371, Mem-Gallery 298. "
      "`full_context` roda em subconjunto, como pré-registrado: MemEye 96 (12 por tarefa), Mem-Gallery 60 (15 por cenário); EMemBench todas as 650.", "",
      "| Sistema | Benchmark | Modo | N | Esperado | OK |", "|---|---|---|---|---|---|"]
for v in o["verificacao_n"]:
    T.append(f"| {v['system']} | {v['bench']} | {v['mode']} | {v['n']} | {v['expected']} | {'sim' if v['ok'] else 'NÃO'} |")
T += ["", "Orçamento e redução de memória (soma das memórias de todos os cenários/episódios; as variantes rag e full compartilham a mesma memória). "
      "T_full = tokens da memória do contexto completo; teto = ⌊0,6·T_full⌋ por cenário/episódio, cabeçalhos incluídos.", "",
      "| Benchmark | Sistema | Tokens guardados | T_full | Redução | Teto respeitado em todas as memórias | `budget_ok` | Chamadas de legenda | Chamadas de consolidação (H2 / teto H3) | Tokens gerados incl. linhas-chave (H2 / teto H3) |",
      "|---|---|---|---|---|---|---|---|---|---|"]
for m in o["memoria"]:
    if m.get("mode") == "rag":
        extra = f"{m['consol']} / {m['consol_h3']} | {m['gen']} / {m['gen_teto']}" if m["system"] == "H2 v4" else f"{m['consol']} | {m['gen']}"
        T.append(f"| {m['bench']} | {m['system']} | {m['stored']} | {m['full']} | {100*m['reducao']:.1f} % | {'sim' if m['teto_ok'] else 'NÃO'} | "
                 f"{'sim' if m['system']=='H2 v4' and m['budget_ok'] else ('—' if m['system']!='H2 v4' else 'NÃO')} | {m['caption']} | {extra} |")
T += ["", "Fase 1 guarda tudo (0 % de redução): `full_context` e `dense_rag` mantêm todas as imagens e tokens: " +
      "; ".join(f"{m['bench']} {m['system']} {m['stored']} tokens" for m in o["memoria"] if m["system"] in ("dense_rag", "full_context")) + ".", "",
      "Reprodutibilidade (perguntas antigas reexecutadas dentro do conjunto maior, mesma métrica principal):", "",
      "| Benchmark | Sistema | Modo | Perguntas antigas | Idênticas | Média antiga | Média nova |", "|---|---|---|---|---|---|---|"]
for r in o["reprodutibilidade"]:
    T.append(f"| {r['bench']} | {r['system']} | {r['mode']} | {r['n_old']} | {r['identicas']} | {g(r['media_antiga'])} | {g(r['media_nova'])} |")
T += ["", "H2 v4 e H3 v2 no MemEye reproduzem as predições antigas bit a bit. A H2 v4 no Mem-Gallery também. A H3 v2 no Mem-Gallery **não**: "
      "só 17–18 das 40 perguntas antigas coincidem. Causa não confirmada: nas rodadas anteriores a H3 do Mem-Gallery vinha da pasta `v1`; "
      "agora as notas foram regeradas (`n_summary_cached` = 0, 88 chamadas de consolidação, orçamento v2) e saíram um pouco diferentes (48 786 tokens guardados contra 48 989 antes). "
      "Nas 40 perguntas antigas, F1 caiu de 0,443 para 0,412 (rag) e de 0,449 para 0,428 (full). Isso favorece a H2 v4 no teste do Mem-Gallery e deve ser lido com esse cuidado.", ""]

# --- consolidada
T += ["## 2. Tabela consolidada: sono (H2 v4) × sumarização (H3 v2) × baselines da Fase 1", "",
      "Médias da métrica principal. `full_context` do MemEye (96) e do Mem-Gallery (60) é subconjunto; nas diferenças pareadas abaixo (seção 6) o subconjunto é respeitado. "
      "Memória: tokens guardados / redução em relação a T_full.", "",
      "| Benchmark | Modo | H2 v4 | H3 v2 | Dif. H2 v4 − H3 v2 [IC 95 %] | dense_rag | full_context | Memória H2 v4 | Memória H3 v2 | Memória Fase 1 |",
      "|---|---|---|---|---|---|---|---|---|---|"]
prim = {(r["bench"], r["mode"]): r for r in o["primarios"]}
memd = {(m["bench"], m["system"]): m for m in o["memoria"] if m.get("mode") == "rag" or m["system"] in ("dense_rag", "full_context")}
for c in o["consolidada"]:
    p = prim[(c["bench"], c["mode"])]; b = c["bench"]
    T.append(f"| {BN[b]} | {c['mode']} | {g(c['H2 v4']['mean'])} (n={c['H2 v4']['n']}) | {g(c['H3 v2']['mean'])} | {f(p['diff'])} [{f(p['lo'])}; {f(p['hi'])}] | "
             f"{g(c['dense_rag']['mean'])} (n={c['dense_rag']['n']}) | {g(c['full_context']['mean'])} (n={c['full_context']['n']}) | "
             f"{memd[(b,'H2 v4')]['stored']} ({100*memd[(b,'H2 v4')]['reducao']:.1f} %) | {memd[(b,'H3 v2')]['stored']} ({100*memd[(b,'H3 v2')]['reducao']:.1f} %) | "
             f"{memd[(b,'full_context')]['stored']} (0 %) |")

# --- primários
T += ["", "## 3. Os 6 testes primários (H2 v4 − H3 v2), Holm sobre os 6", "",
      "Bootstrap pareado 10 000 (semente 20261212); permutação por troca de sinal 10 000; McNemar exato = binomial sobre vitórias/derrotas por pergunta "
      "(no EMemBench a acurácia tem 3 valores parciais; no MemEye o EM é média de 4 rotações, então o McNemar é só indicativo); "
      "TOST com margem ±0,05 (aproximação normal; equivalente se p ≤ 0,05, o que equivale a IC 90 % dentro da margem); "
      "IC em dois níveis = bootstrap por grupo (episódio/tarefa/cenário) e depois por pergunta. DMD observada = (1,960+0,842)·DP/√n.", "",
      "| Benchmark | Modo | N | H2 v4 | H3 v2 | Diferença | IC 95 % | V / D / E | p perm. | **p Holm (6)** | p Holm (3, no modo) | p McNemar | p TOST | p TOST Holm (6) | IC 90 % | IC 95 % em 2 níveis (grupos) | DMD obs. | **Classe pré-registrada** |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in o["primarios"]:
    T.append(f"| {BN[r['bench']]} | {r['mode']} | {r['n']} | {g(r['mean_a'])} | {g(r['mean_b'])} | {f(r['diff'])} | [{f(r['lo'])}; {f(r['hi'])}] | {r['wins']} / {r['losses']} / {r['ties']} | "
             f"{pf(r['p'])} | **{pf(r['p_holm6'])}** | {pf(r['p_holm_modo'])} | {pf(r['mcnemar'])} | {pf(r['p_tost'])} | {pf(r['p_tost_holm6'])} | [{f(r['lo90'])}; {f(r['hi90'])}] | "
             f"[{f(r['c_lo'])}; {f(r['c_hi'])}] ({r['k']} grupos) | {g(r['mdd'])} | {CL[r['classe']]} |")
T += ["", "Secundária (MemEye, métrica estrita, binária):", "", "| Modo | N | Diferença | IC 95 % | V / D | p perm. | p McNemar |", "|---|---|---|---|---|---|---|"]
for r in o["secundarios_memeye_strict"]:
    T.append(f"| {r['mode']} | {r['n']} | {f(r['diff'])} | [{f(r['lo'])}; {f(r['hi'])}] | {r['wins']} / {r['losses']} | {pf(r['p'])} | {pf(r['mcnemar'])} |")

# --- agregado
T += ["", "## 4. Análise agregada dos três benchmarks (pré-registrada), H2 v4 − H3 v2", "",
      "Permutação sobre diferenças por pergunta padronizadas por benchmark; meta-análise de efeitos aleatórios (DerSimonian–Laird) sobre as diferenças médias brutas "
      "(escalas diferentes: interpretar com cautela); IC em dois níveis = bootstrap por grupo e pergunta dentro de cada benchmark, 3 000 repetições. "
      "Holm sobre os 2 modos.", "",
      "| Modo | Média padronizada | IC 95 % | p perm. | p Holm (2 modos) | Meta-análise RE | IC 95 % | p | τ² | IC 95 % padronizado em 2 níveis | EMemBench / MemEye / Mem-Gallery |",
      "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in o["agregado"]:
    pb = r["per_bench"]
    T.append(f"| {r['mode']} | {f(r['z'])} | [{f(r['lo'])}; {f(r['hi'])}] | {pf(r['p'])} | {pf(r['p_holm_modos'])} | {f(r['meta'])} | [{f(r['meta_lo'])}; {f(r['meta_hi'])}] | {pf(r['meta_p'])} | {g(r['tau2'],4)} | "
             f"[{f(r['c_lo'])}; {f(r['c_hi'])}] | {f(pb['emembench'])} / {f(pb['memeye'])} / {f(pb['memgallery'])} |")

# --- sensibilidade
S = o["sensibilidade"]
T += ["", "## 5. Sensibilidade", "", "**EMemBench por episódio** (H2 v4 − H3 v2; sem correção, descritivo):", "",
      "| Modo | Episódio | N | Diferença | IC 95 % | p perm. |", "|---|---|---|---|---|---|"]
for r in S["emembench_por_episodio"]:
    T.append(f"| {r['mode']} | {r['grupo']} | {r['n']} | {f(r['diff'])} | [{f(r['lo'])}; {f(r['hi'])}] | {pf(r['p'])} |")
T += ["", "**EMemBench: perguntas factuais × \"not answerable\"** (resposta correta = \"not answerable\"):", "", "| Modo | Grupo | N | Diferença | IC 95 % | p perm. |", "|---|---|---|---|---|---|"]
for r in S["emembench_factual_vs_na"]:
    T.append(f"| {r['mode']} | {r['grupo']} | {r['n']} | {f(r['diff'])} | [{f(r['lo'])}; {f(r['hi'])}] | {pf(r['p'])} |")
T += ["", "**Por tarefa/cenário** (MemEye e Mem-Gallery; descritivo, sem correção):", "", "| Benchmark | Modo | Tarefa | N | Diferença | IC 95 % | p perm. |", "|---|---|---|---|---|---|---|"]
for r in S["por_tarefa"]:
    T.append(f"| {r['bench']} | {r['mode']} | {r['grupo']} | {r['n']} | {f(r['diff'])} | [{f(r['lo'])}; {f(r['hi'])}] | {pf(r['p'])} |")

# --- baselines
T += ["", "## 6. H2 v4 e H3 v2 contra a Fase 1 (pareado nas perguntas em comum)", "",
      "Holm sobre os 12 testes de cada sistema (3 benchmarks × 2 modos × 2 baselines). \"Modo\" é o modo do sistema (rag ou full); as baselines são as mesmas nos dois.", "",
      "| Sistema | Benchmark | Modo | Baseline | N | Sistema | Baseline | Diferença | IC 95 % | p perm. | p Holm (12) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in o["contra_baselines"]:
    T.append(f"| {r['sistema']} | {BN[r['bench']]} | {r['mode']} | {r['baseline']} | {r['n']} | {g(r['mean_a'])} | {g(r['mean_b'])} | {f(r['diff'])} | [{f(r['lo'])}; {f(r['hi'])}] | {pf(r['p'])} | {pf(r['p_holm12'])} |")
(E / "TABELAS.md").write_text("# Tabelas da análise pré-registrada — amostra maior (13/12/2026)\n\nGeradas por `analise_significancia.py` e `gerar_relatorio.py` a partir de `analise_significancia.json`.\n\n" + "\n".join(T) + "\n")
print("tabelas ok")
