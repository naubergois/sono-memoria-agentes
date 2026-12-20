#!/usr/bin/env python3
"""TABELAS.md a partir de analise_v5.json (sem modelo)."""
import json
from pathlib import Path
E = Path(__file__).resolve().parent; o = json.load(open(E / "analise_v5.json"))
f = lambda x: f"{x:+.3f}".replace(".", ","); g = lambda x: f"{x:.3f}".replace(".", ",")
pf = lambda p: "<0,001" if p < 0.001 else (f"{p:.4f}".replace(".", ",") if 0.045 <= p < 0.055 else g(p))
BN = {"emembench": "EMemBench (acurácia)", "memeye": "MemEye (EM sem viés)", "memgallery": "Mem-Gallery (F1)"}
H = "| N | Diferença [IC 95 %] | V / D | p perm. | p Holm | p TOST | IC 95 % 2 níveis | DMD obs. | Classe |"
def row(r, lead, holm="p_holm6"):
    c = f"[{f(r['c_lo'])}; {f(r['c_hi'])}] ({r['k']})" if "c_lo" in r else "—"
    return f"| {lead} | {r['n']} | {f(r['diff'])} [{f(r['lo'])}; {f(r['hi'])}] | {r['wins']} / {r['losses']} | {pf(r['p'])} | {pf(r[holm]) if holm in r else '—'} | {pf(r['p_tost'])} | {c} | {g(r['mdd'])} | {r.get('classe','—')} |"
T = ["# Tabelas — análise pré-registrada da H2 v5", "", "Geradas por `analise_v5.py` + `gerar_tabelas_v5.py`. Bootstrap pareado e permutação 10 000 (semente 20261212), TOST ±0,05, IC em dois níveis (grupo = episódio/tarefa/cenário). Classe: melhor/pior se p Holm < 0,05; equivalente se IC 95 % ⊂ ±0,05; senão inconclusivo.", "",
     "## 1. Primários: H2 v5 − H3 v2 (Holm sobre 6)", "", "| Benchmark / modo | v5 | v4 | H3 v2 " + H, "|---" * 12 + "|"]
for r in o["primarios"]:
    T.append(f"| {BN[r['bench']]} {r['mode']} | {g(r['mean_a'])} | {g(r['v4'])} | {g(r['mean_b'])} " + row(r, "")[2:].split("|", 1)[1] if False else
             f"| {BN[r['bench']]} {r['mode']} | {g(r['mean_a'])} | {g(r['v4'])} | {g(r['mean_b'])} | {r['n']} | {f(r['diff'])} [{f(r['lo'])}; {f(r['hi'])}] | {r['wins']} / {r['losses']} | {pf(r['p'])} | {pf(r['p_holm6'])} | {pf(r['p_tost'])} | [{f(r['c_lo'])}; {f(r['c_hi'])}] ({r['k']}) | {g(r['mdd'])} | {r['classe']} |")
T += ["", "MemEye estrito (secundário): " + "; ".join(f"{r['mode']} {f(r['diff'])} [{f(r['lo'])}; {f(r['hi'])}], p {pf(r['p'])}" for r in o["memeye_strict"]) + ".", "",
      "## 2. Agregado por modo (diferenças padronizadas por benchmark; Holm sobre os 2 modos)", "", "| Contraste | Modo | Média padronizada [IC 95 %] | p perm. | p Holm | Meta RE [IC 95 %] | p | IC 2 níveis | Por benchmark (E / M / G) |", "|---|---|---|---|---|---|---|---|---|"]
for nm, k in (("v5 − H3 v2 (critério)", "agregado_v5_h3"), ("v5 − v4 (descritivo)", "agregado_v5_v4")):
    for r in o[k]:
        pb = r["per_bench"]
        T.append(f"| {nm} | {r['mode']} | {f(r['z'])} [{f(r['lo'])}; {f(r['hi'])}] | {pf(r['p'])} | {pf(r['p_holm_modos'])} | {f(r['meta'])} [{f(r['meta_lo'])}; {f(r['meta_hi'])}] | {pf(r['meta_p'])} | [{f(r['c_lo'])}; {f(r['c_hi'])}] | {f(pb['emembench'])} / {f(pb['memeye'])} / {f(pb['memgallery'])} |")
c = o["criterio"]
T += ["", "## 3. Critério de sucesso (declarado no DESENHO-V5 §7)", "",
      f"- (i) v5 melhor que H3 v2 em ≥ 1 primário com Holm < 0,05: **{'sim' if c['c1_algum_primario_melhor'] else 'não'}** (menor p Holm entre os testes a favor da v5: EMemBench rag, {pf(o['primarios'][0]['p_holm6'])}).",
      f"- (ii) agregado full sem perda significativa após Holm: **{'não houve perda' if not c['c2_perda_agregado_full'] else 'houve perda'}** (z = {f(c['agregado_full_z'])}, p Holm = {pf(c['agregado_full_p_holm'])}).",
      f"- Sucesso (i E ii): **{'sim' if c['sucesso'] else 'não'}**.", "",
      "## 4. Secundário: factuais × \"not answerable\" no EMemBench (descritivo, sem correção)", "", "| Modo | Contraste | Grupo | N | A | B | Diferença [IC 95 %] | p perm. |", "|---|---|---|---|---|---|---|---|"]
for r in o["factual_vs_na"]:
    lab = {"H3 v2": "v5 − H3 v2", "H2 v4": "v5 − v4"}.get(r["contra"], "v4 − H3 v2 (referência)")
    T.append(f"| {r['mode']} | {lab} | {r['grupo']} | {r['n']} | {g(r['mean_a'])} | {g(r['mean_b'])} | {f(r['diff'])} [{f(r['lo'])}; {f(r['hi'])}] | {pf(r['p'])} |")
T += ["", "## 5. v5 − v4 (descritivo; Holm sobre 6)", "", "| Benchmark / modo " + H, "|---" * 10 + "|"]
for r in o["v5_vs_v4"]: T.append(row(r, f"{BN[r['bench']]} {r['mode']}"))
T += ["", "## 6. v5 contra Fase 1 (descritivo; Holm sobre 12; full_context em subconjunto: MemEye 96, Mem-Gallery 60)", "", "| Benchmark / modo | Baseline | N | Diferença [IC 95 %] | p Holm (12) |", "|---|---|---|---|---|"]
for r in o["v5_vs_fase1"]: T.append(f"| {BN[r['bench']]} {r['mode']} | {r['baseline']} | {r['n']} | {f(r['diff'])} [{f(r['lo'])}; {f(r['hi'])}] | {pf(r['p_holm12'])} |")
T += ["", "## 7. Médias por sistema", "", "| Benchmark / modo | v5 | v4 | H3 v2 | dense_rag | full_context |", "|---|---|---|---|---|---|"]
for r in o["consolidada"]: T.append(f"| {BN[r['bench']]} {r['mode']} | " + " | ".join(f"{g(r[s]['mean'])} (n={r[s]['n']})" for s in ("H2 v5", "H2 v4", "H3 v2", "dense_rag", "full_context")) + " |")
T += ["", "## 8. Orçamento e memória (soma das memórias; rag e full compartilham a memória)", "", "| Benchmark | Sistema | Tokens guardados | T_full | Redução | Teto ⌊0,6·T_full⌋ por memória | budget_ok | Consolidação (v5 / teto H3) | Tokens gerados + âncoras + registro (v5 / teto H3) | Replay / protótipos | Âncoras (tokens) | Registro (tokens) | Fração de âncoras mín–máx |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for m in o["memoria_v5"]:
    T.append(f"| {m['bench']} | H2 v5 | {m['stored']} | {m['full']} | {100*m['reducao']:.1f} % | {'sim' if m['teto_ok'] else 'NÃO'} | {'sim' if m['budget_ok'] else 'NÃO'} | {m['consol']} / {m['consol_h3']} | {m['gen']} / {m['gen_teto']} | {m['replay_calls']} / {m['proto_calls']} | {m['anchor_tokens']} | {m['ledger_tokens']} | {g(m['anchor_frac_min'])}–{g(m['anchor_frac_max'])} |")
for m in o["memoria_ref"]:
    if m["system"] in ("H2 v4", "H3 v2"): T.append(f"| {m['bench']} | {m['system']} | {m['stored']} | {m['full']} | {100*m['reducao']:.1f} % | — | — | {m['consol']} | {m['gen']} | — | — | — | — |")
T += ["", "## 9. Sensibilidade: EMemBench por episódio, v5 − H3 v2", "", "| Modo | Episódio | N | Diferença |", "|---|---|---|---|"]
for r in o["sensibilidade"]["emembench_por_episodio"]: T.append(f"| {r['mode']} | {r['grupo']} | {r['n']} | {f(r['diff'])} |")
T += ["", "## 10. Sensibilidade: por tarefa/cenário, v5 − H3 v2 (sem correção)", "", "| Benchmark | Modo | Tarefa | N | Diferença |", "|---|---|---|---|---|"]
for r in o["sensibilidade"]["por_tarefa"]: T.append(f"| {r['bench']} | {r['mode']} | {r['grupo']} | {r['n']} | {f(r['diff'])} |")
(E / "TABELAS.md").write_text("\n".join(T) + "\n"); print("ok")
