#!/usr/bin/env python3
"""Análise pré-registrada das ablações (DESENHO.md, seções 3–4). Só lê predições e métricas salvas (sem modelo).
Bootstrap pareado e permutação: 10 000, semente 20261212. Referências: H2 v4 rag e H3 v2 rag da amostra maior."""
import ast, json, math, re, sys
from pathlib import Path
import numpy as np

E = Path(__file__).resolve().parent; X = E.parent; ROOT = X.parent
sys.path.insert(0, str(X / "2026-12-13_amostra_maior"))
import importlib.util
spec = importlib.util.spec_from_file_location("am", X / "2026-12-13_amostra_maior" / "analise_significancia.py")
# só as funções: o script da amostra maior roda tudo no import, então reimplementamos o mínimo aqui
from scipy import stats
sys.path.insert(0, str(ROOT / "src"))
from sono.sleep import _STOP  # noqa: E402

B, SEED, MARGIN = 10000, 20261212, 0.05
ZA, ZB = stats.norm.ppf(0.975), stats.norm.ppf(0.80)
BENCH = ["emembench", "memeye", "memgallery"]
METRIC = {"emembench": ("score", "acurácia"), "memeye": ("em", "EM sem viés"), "memgallery": ("f1", "F1")}
AM, P1, H3D, V4D = X / "2026-12-13_amostra_maior", X / "2026-12-11_baselines_zero", X / "2026-12-11_h3_sumarizacao", X / "2026-12-12_h2v4_sono"
F3 = ["no_prio", "no_proto", "no_graph", "no_prune", "no_keylines", "no_capv4", "no_bm25", "replay_prio"]


def dirs(system, bench):
    if system == "v4":
        if bench == "emembench":
            return [("seed1", V4D / "emembench" / "sleep_rag")] + [(f"seed{s}", AM / f"emembench_s{s}" / "sleep_rag") for s in (2, 3, 4)]
        return [("-", AM / bench / "sleep_rag")]
    if system == "H3":
        if bench == "emembench":
            return [("seed1", H3D / "emembench" / "summ_rag")] + [(f"seed{s}", AM / f"emembench_s{s}" / "summ_rag") for s in (2, 3, 4)]
        return [("-", AM / bench / "summ_rag")]
    if bench == "emembench":
        return [(f"seed{s}", E / f"emembench_s{s}" / f"sleep_rag_{system}") for s in (1, 2, 3, 4)]
    return [("-", E / bench / f"sleep_rag_{system}")]


def load(system, bench):
    rows = {}
    for cl, d in dirs(system, bench):
        for r in map(json.loads, open(d / "predictions.jsonl")):
            if bench == "emembench":
                k = (cl, r["id"], r["difficulty"]); r["_cl"] = cl
                r["_na"] = str(r.get("gt", "")).strip().lower() == "not answerable"
            else:
                k = (r["task"], r["qa_index"]); r["_cl"] = r["task"]
            rows[k] = r
    return rows


_cache = {}
def vec(system, bench):
    if (system, bench) not in _cache:
        R = load(system, bench); mk = METRIC[bench][0]
        _cache[(system, bench)] = {k: float(v[mk]) for k, v in R.items()}, {k: v["_cl"] for k, v in R.items()}
    return _cache[(system, bench)]


def boot_ci(d, rng, lvl=95):
    m = d[rng.integers(0, len(d), size=(B, len(d)))].mean(axis=1); a = (100 - lvl) / 2
    return float(np.percentile(m, a)), float(np.percentile(m, 100 - a))


def perm_p(d, rng):
    if not np.any(d != 0): return 1.0
    obs = abs(d.mean()); s = rng.choice([-1.0, 1.0], size=(B, len(d)))
    return float((np.sum(np.abs((s * d).mean(axis=1)) >= obs - 1e-12) + 1) / (B + 1))


def cluster_ci(d, cl, rng, reps=3000):
    gs = [d[cl == c] for c in sorted(set(cl))]; out = np.empty(reps)
    for b in range(reps):
        tot = cnt = 0
        for g in rng.integers(0, len(gs), size=len(gs)):
            x = gs[g]; y = x[rng.integers(0, len(x), size=len(x))]; tot += y.sum(); cnt += len(y)
        out[b] = tot / cnt
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)), len(gs)


def compare(a, b, cl):
    d = a - b; n = len(d); rng = np.random.default_rng(SEED)
    lo, hi = boot_ci(d, rng); lo90, hi90 = boot_ci(d, rng, 90); p = perm_p(d, rng)
    sd = float(d.std(ddof=1)) if n > 1 else 0.0; se = sd / math.sqrt(n) if sd > 0 else 1e-9
    w, l = int((d > 1e-12).sum()), int((d < -1e-12).sum())
    pt = max(1 - stats.norm.cdf((d.mean() + MARGIN) / se), stats.norm.cdf((d.mean() - MARGIN) / se))
    clo, chi, k = cluster_ci(d, np.asarray(cl), np.random.default_rng(SEED + 1))
    return dict(n=n, mean_a=float(a.mean()), mean_b=float(b.mean()), diff=float(d.mean()), lo=lo, hi=hi, lo90=lo90, hi90=hi90,
                p=p, sd=sd, mdd=(ZA + ZB) * sd / math.sqrt(n), wins=w, losses=l, ties=n - w - l, p_tost=float(pt),
                mcnemar=float(stats.binomtest(w, w + l, 0.5).pvalue) if (w + l) else 1.0, c_lo=clo, c_hi=chi, k=k)


def holm(ps):
    ps = np.asarray(ps, float); order = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return adj.tolist()


def paired(sa, sb, bench, keys=None, avg_b=None):
    A, cl = vec(sa, bench)
    Bs = [vec(x, bench)[0] for x in (avg_b or [sb])]
    ks = sorted(set(A).intersection(*[set(b) for b in Bs]), key=str)
    if keys is not None: ks = [k for k in ks if k in keys]
    a = np.array([A[k] for k in ks]); b = np.mean([[bb[k] for k in ks] for bb in Bs], axis=0)
    return a, b, [cl[k] for k in ks], ks


def classify(r, padj, sign=+1):
    """sign=+1: diferença = melhor − pior esperado (v4 − ablação)."""
    if padj < 0.05: return "positivo" if r["diff"] > 0 else "negativo"
    if r["lo"] >= -MARGIN and r["hi"] <= MARGIN: return "equivalente"
    return "inconclusivo"


# ---------------------------------------------------------------- interferência (só texto bruto, sem modelo)
WORD = re.compile(r"[a-z]{3,}")
def content(text): return {w for w in WORD.findall(text.lower()) if w not in _STOP}
def _lit(x):
    if isinstance(x, str):
        try: return ast.literal_eval(x)
        except Exception: return [x]
    return x

interf = {}
for bench, root in [("memeye", ROOT / "data/raw/memeye/data/dialog"), ("memgallery", ROOT / "data/raw/mem-gallery/data/dialog")]:
    tasks = sorted({k[0] for k in vec("v4", bench)[0]})
    for t in tasks:
        j = json.load(open(root / f"{t}.json"))
        sess = {}
        for s in j["multi_session_dialogues"]:
            txt = []
            for rd in _lit(s["dialogues"]):
                for kk, v in rd.items():
                    if kk in ("user", "assistant") or "caption" in kk:
                        txt.append(" ".join(map(str, _lit(v))) if not isinstance(v, str) or v.startswith("[") else v)
            sess[s["session_id"]] = content(" ".join(txt))
        for qi, qa in enumerate(j["human-annotated QAs"]):
            ev = [str(x) for x in _lit(qa.get("session_id", [])) or []]
            sc, = [max([max([len(sess[e] & sess[o]) / max(1, len(sess[e] | sess[o])) for o in sess if o != e] or [0.0])
                        for e in ev if e in sess] or [float("nan")])]
            interf[(bench, t, qi)] = dict(score=sc, multi=len(ev) >= 2)
hi_sets, med = {}, {}
for bench in ("memeye", "memgallery"):
    ks = list(vec("v4", bench)[0])
    sc = np.array([interf[(bench,) + k]["score"] for k in ks])
    med[bench] = float(np.nanmedian(sc))
    hi_sets[bench] = {k for k, s in zip(ks, sc) if not np.isnan(s) and s >= med[bench]}

out = dict(interferencia=dict(mediana=med, n_alta={b: len(v) for b, v in hi_sets.items()},
                              n_nan={b: int(np.isnan([interf[(b,) + k]["score"] for k in vec("v4", b)[0]]).sum()) for b in hi_sets}))
# ---------------------------------------------------------------- F1
f1 = []
for bench in BENCH:
    a, b, cl, ks = paired("replay_prio", None, bench, avg_b=["replay_rand_s0", "replay_rand_s1", "replay_rand_s2"])
    r = compare(a, b, cl); r.update(bench=bench, seeds={s: float(np.mean([vec(f"replay_rand_{s}", bench)[0][k] for k in ks])) for s in ("s0", "s1", "s2")})
    f1.append(r)
for r, q in zip(f1, holm([r["p"] for r in f1])): r["p_holm"] = q; r["classe"] = classify(r, q)
out["F1"] = f1
# ---------------------------------------------------------------- F2
f2 = []
for bench in BENCH:
    a, b, cl, _ = paired("v4", "sep_off", bench); r = compare(a, b, cl); r.update(bench=bench, subset="geral"); f2.append(r)
for bench in ("memeye", "memgallery"):
    a, b, cl, _ = paired("v4", "sep_off", bench, keys=hi_sets[bench]); r = compare(a, b, cl); r.update(bench=bench, subset="alta interferência"); f2.append(r)
for r, q in zip(f2, holm([r["p"] for r in f2])): r["p_holm"] = q; r["classe"] = classify(r, q)
f2s = []
for bench in ("memeye", "memgallery"):
    ms = {k for k in vec("v4", bench)[0] if interf[(bench,) + k]["multi"]}
    if len(ms) > 1:
        a, b, cl, _ = paired("v4", "sep_off", bench, keys=ms); r = compare(a, b, cl); r.update(bench=bench, subset="evidência em ≥2 sessões"); f2s.append(r)
    lo_ = set(vec("v4", bench)[0]) - hi_sets[bench]
    a, b, cl, _ = paired("v4", "sep_off", bench, keys=lo_); r = compare(a, b, cl); r.update(bench=bench, subset="baixa interferência"); f2s.append(r)
out["F2"], out["F2_secundario"] = f2, f2s
# ---------------------------------------------------------------- F3
f3 = []
for ab in F3:
    for bench in BENCH:
        a, b, cl, _ = paired("v4", ab, bench); r = compare(a, b, cl); r.update(ablacao=ab, bench=bench); f3.append(r)
for r, q in zip(f3, holm([r["p"] for r in f3])): r["p_holm"] = q; r["classe"] = classify(r, q)
geral = {}
for ab in F3:
    cs = [r["classe"] for r in f3 if r["ablacao"] == ab]
    geral[ab] = "contribui em geral" if cs.count("positivo") >= 2 and "negativo" not in cs else (
        "atrapalha em geral" if cs.count("negativo") >= 2 and "positivo" not in cs else "sem efeito geral")
out["F3"], out["F3_geral"] = f3, geral
# ---------------------------------------------------------------- agregado por ablação (secundário)
agg = []
for ab in ["replay_prio_vs_rand", "sep_off"] + F3:
    zs, raws = [], []
    for bench in BENCH:
        if ab == "replay_prio_vs_rand":
            a, b, cl, _ = paired("replay_prio", None, bench, avg_b=["replay_rand_s0", "replay_rand_s1", "replay_rand_s2"])
        else:
            a, b, cl, _ = paired("v4", ab, bench)
        d = a - b; raws.append(d); zs.append(d / d.std(ddof=1) if d.std(ddof=1) > 0 else d)
    z = np.concatenate(zs); rng = np.random.default_rng(SEED); p = perm_p(z, rng); lo, hi = boot_ci(z, rng)
    est = np.array([d.mean() for d in raws]); se = np.array([max(1e-9, d.std(ddof=1) / math.sqrt(len(d))) for d in raws])
    w = 1 / se**2; fx = (w * est).sum() / w.sum(); Q = (w * (est - fx)**2).sum()
    tau2 = max(0.0, (Q - 2) / (w.sum() - (w**2).sum() / w.sum())); wr = 1 / (se**2 + tau2)
    mu = (wr * est).sum() / wr.sum(); smu = math.sqrt(1 / wr.sum())
    agg.append(dict(ablacao=ab, z=float(z.mean()), lo=lo, hi=hi, p=p, meta=float(mu), meta_lo=float(mu - ZA * smu), meta_hi=float(mu + ZA * smu),
                    meta_p=float(2 * stats.norm.sf(abs(mu / smu))), tau2=float(tau2)))
for r, q in zip(agg[2:], holm([r["p"] for r in agg[2:]])): r["p_holm_familia"] = q
agg[0]["p_holm_familia"] = agg[0]["p"]; agg[1]["p_holm_familia"] = agg[1]["p"]
out["agregado"] = agg
# ---------------------------------------------------------------- descritivo: médias, memória, orçamento, contra H3
desc = []
for sysn in ["v4", "H3", "replay_prio", "replay_rand_s0", "replay_rand_s1", "replay_rand_s2", "sep_off"] + F3[:-1]:
    row = dict(sistema=sysn)
    for bench in BENCH:
        A, _ = vec(sysn, bench); row[bench] = float(np.mean(list(A.values()))); row["n_" + bench] = len(A)
        st = fu = calls = rep = 0; ok = True; taus = set(); cross = 0
        for cl, d in dirs(sysn, bench):
            m = json.load(open(d / "metrics.json"))
            offs = [m["memory_footprint_total"]["offline"]] if bench == "emembench" else [t["offline"] for t in m["per_task"].values()]
            for o in offs:
                st += o.get("stored_tokens", 0); fu += o.get("full_tokens", 0); calls += o.get("n_consolidation_calls", 0)
                rep += o.get("n_replay_calls", 0); ok &= bool(o.get("budget_ok", True)) and o.get("stored_tokens", 0) <= o.get("store_token_ceiling", 1e18)
                taus.add(str(o.get("cluster_tau")))
        row["mem_" + bench] = dict(stored=st, full=fu, reducao=(1 - st / fu) if fu else None, calls=calls, replay_calls=rep, budget_ok=ok, taus=sorted(taus))
        if sysn not in ("v4", "H3"):
            a, b, cl, _ = paired(sysn, "H3", bench); row["vsH3_" + bench] = dict(diff=float((a - b).mean()), lo=boot_ci(a - b, np.random.default_rng(SEED))[0], hi=boot_ci(a - b, np.random.default_rng(SEED))[1])
    desc.append(row)
out["descritivo"] = desc
# reprodutibilidade da execução refeita (emembench_s2 replay_rand_s0): só checagem de contagem
json.dump(out, open(E / "analise_ablacoes.json", "w"), ensure_ascii=False, indent=1, default=float)
print("ok")
