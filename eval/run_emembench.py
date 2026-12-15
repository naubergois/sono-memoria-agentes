#!/usr/bin/env python3
"""EMemBench (Crafter, visual) zero baselines, fully local.

EMemBench is a benchmark *generator*: play -> log -> programmatic QA -> answer -> score.
Deviations from the official pipeline (all documented in data/README.md and results.md):
  * play: the official runner run_crafter_openai.py is executed unchanged except that its OpenAI client is
    replaced in-process by a seeded RANDOM policy (no VLM agent, no network). This is the paper's
    "controlled-exposure" setting: every baseline answers about the same fixed trajectory.
  * QA generation: official generate_crafter_qa.py, but paraphrase_text (calls gpt-4o) is replaced by identity,
    and we answer with --source question (the templated question text).
  * answering: official prompts/prelude/timeline/mosaic/JSON-batch format and official eval_score.py scoring,
    with a local MLX VLM instead of an OpenAI-compatible API.

Subcommands: play | gen | answer
"""
from __future__ import annotations

import argparse
import io
import json
import os
import random
import sys
import time
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# código em ROOT (worktree); dados/modelos/caches em DROOT (SONO_DATA_ROOT; padrão = ROOT). A nova tese usa o projeto principal como
# DROOT para que os caminhos absolutos nas chaves de cache (legendas, notas da H3 v2) coincidam com os das rodadas anteriores.
DROOT = Path(os.environ.get("SONO_DATA_ROOT", str(ROOT)))
VG = ROOT / "third_party/EMemBench/visual_game"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(VG))
WORK = DROOT / "data/raw/emembench"

ACTION_WEIGHTS = {  # seeded random exploration policy (heuristic weights, documented)
    0: 0.5, 1: 4, 2: 4, 3: 4, 4: 4, 5: 6, 6: 0.7, 7: 0.5, 8: 0.6, 9: 0.2, 10: 0.4,
    11: 0.6, 12: 0.3, 13: 0.1, 14: 0.5, 15: 0.2, 16: 0.1,
}


class _RandomPolicyClient:
    def __init__(self, seed, names):
        self.rng = random.Random(seed)
        self.names = names
        self.chat = types.SimpleNamespace(completions=types.SimpleNamespace(create=self._create))

    def _create(self, **kw):
        ids, w = zip(*ACTION_WEIGHTS.items())
        a = self.rng.choices(ids, weights=w, k=1)[0]
        txt = json.dumps({"action_id": a, "action_name": self.names[a], "reason": ""})
        msg = types.SimpleNamespace(content=txt)
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)])


def cmd_play(a):
    WORK.mkdir(parents=True, exist_ok=True)
    os.chdir(WORK)
    if not Path("instructions").exists():
        os.symlink(VG / "instructions", "instructions")
    import crafter  # (import first: crafter only uses gym if it is really installed)
    if not hasattr(crafter.Env, "close"):
        crafter.Env.close = lambda self: None  # runner calls env.close(); crafter>=1.8 Env has none without gym
    try:
        import gym  # noqa
    except Exception:
        sys.modules["gym"] = types.ModuleType("gym")  # runner imports gym but only uses it in a fallback path
    os.environ["OPENAI_MODEL"] = "randompolicy"
    os.environ.setdefault("OPENAI_API_KEY", "local-no-network")
    os.environ.setdefault("OPENAI_BASE_URL", "https://local.invalid/v1")  # never contacted
    import run_crafter_openai as rc
    rc.OPENAI_MODEL = "randompolicy"
    rc.OpenAI = lambda **kw: _RandomPolicyClient(a.policy_seed, rc.ACTIONS)
    sys.argv = ["run_crafter_openai.py", "--seed", str(a.seed), "--steps", str(a.steps), "--history-turns", "10"]
    rc.main()


def latest_run(seed):
    d = WORK / "log" / f"seed{seed}"
    return max([p for p in d.iterdir() if p.is_dir()], key=lambda p: p.stat().st_mtime)


def cmd_gen(a):
    import generate_crafter_qa as g
    g.paraphrase_text = lambda text, rng: text
    run = latest_run(a.seed)
    for dif in a.difficulties:
        outd = WORK / "generated_qa" / f"seed{a.seed}" / run.name / f"DIF_{dif}"
        sys.argv = ["generate_crafter_qa.py", "--log-file", str(run / "logs.jsonl"),
                    "--map-file", str(run / f"map_seed{a.seed}.txt"), "--output-dir", str(outd), "--difficulty", str(dif)]
        g.main()


# ---------------------------------------------------------------- answering
def upscale(src, cache, side):
    from PIL import Image
    os.makedirs(cache, exist_ok=True)
    out = os.path.join(cache, f"up{side}_{Path(src).parent.parent.name}_{Path(src).name}")
    if not os.path.exists(out):
        with Image.open(src) as im:
            im.convert("RGB").resize((side, side), Image.NEAREST).save(out)
    return out


CRAFTER_CAPTION_PROMPT = ("This is one 64x64 frame of the game Crafter (top-down survival game), upscaled. "
                          "Describe in 1-2 sentences what is visible around the player: terrain (grass, sand, water, "
                          "tree, stone, coal, iron, diamond, lava), creatures (cow, zombie, skeleton), placed objects "
                          "(table, furnace, plant) and the inventory bar.")


def cmd_answer(a):
    import answer_crafter_qa as A
    from sono.runtime import Timer, dump, env_info, mlx_peak_gb, peak_rss_gb
    t_wall = time.perf_counter()
    run = latest_run(a.seed)
    frames_dir = run / "frames"
    out_root = Path(a.out) / (a.baseline + a.tag)
    out_root.mkdir(parents=True, exist_ok=True)
    if a.fake_vlm:
        from sono.vlm import EchoVLM
        vlm = EchoVLM('[{"id":"x","answer":"not answerable","explanation":""}]')
    else:
        from sono.vlm import MLXVLM
        vlm = MLXVLM(a.model, image_max_side=a.image_max_side, cache_dir=str(DROOT / "data/cache/img"), max_tokens=a.max_tokens)
    prelude_oai = A.build_instruction_prelude("crafter", str(VG / "instructions/crafter_instructions.json"),
                                              str(VG / "instructions/crafter_icons.png"))
    # convert OpenAI-style prelude to our message format (icon legend saved as a file)
    prelude = [{"role": "system", "content": prelude_oai[0]["content"]},
               {"role": "user", "content": [{"type": "text", "text": prelude_oai[1]["content"][0]["text"]},
                                            {"type": "image", "path": str(VG / "instructions/crafter_icons.png")}]}]
    # The two prelude messages are merged into one user turn below (system kept separate).
    results = {}
    all_rows = []
    for dif in a.difficulties:
        dd = WORK / "generated_qa" / f"seed{a.seed}" / run.name / f"DIF_{dif}"
        qa_rows = A.load_jsonl(dd / "qa.jsonl")
        ctx = A.load_json(dd / "qa_context.json")
        steps = A.get_steps_array(ctx)
        timeline = A.build_context_timeline(ctx)
        tl_lines = timeline.split("\n")
        if a.n_per_dif and a.n_per_dif < len(qa_rows):
            keep = sorted(random.Random(f"{a.sample_seed}:{dif}").sample(range(len(qa_rows)), a.n_per_dif))
        else:
            keep = list(range(len(qa_rows)))
        items = [dict(qid=f"{qa_rows[i].get('template','Q')}_{i:05d}", qtext=(qa_rows[i].get("question") or "").strip(),
                      gold=qa_rows[i].get("gt", ""), raw=qa_rows[i]) for i in keep]
        fr = [(frames_dir / s["frame"], int(s["t"])) for s in steps if s.get("frame") and (frames_dir / s["frame"]).exists()]
        # ---------------- memory store per baseline
        fp = dict(items=len(steps), images=0, bytes=len(timeline.encode()), tokens=vlm.count_text_tokens(timeline))
        store = Timer(); store.__enter__()
        mosaic_paths, captions = [], {}
        if a.baseline == "full_context":
            mos = A.build_mosaic_images(fr, cols=a.mosaic_cols, cell=a.mosaic_cell, per_mosaic_max=a.mosaic_per_image)
            mdir = out_root / f"mosaics_DIF_{dif}"; mdir.mkdir(exist_ok=True)
            for k, b in enumerate(mos[: a.mosaic_per_batch]):
                p = mdir / f"mosaic_{k}.png"; p.write_bytes(b); mosaic_paths.append(str(p))
            fp["images"] = len(fr); fp["bytes"] += sum(os.path.getsize(p) for p, _ in fr)
            fp["tokens"] += sum(vlm.image_tokens(p) for p in mosaic_paths)
        elif a.baseline == "caption_only":
            from sono.memory import CaptionOnlyMemory
            cm = CaptionOnlyMemory(vlm, cache_dir=str(DROOT / "data/cache/captions"))
            cm.CAPTION_PROMPT = CRAFTER_CAPTION_PROMPT
            cm.caption_tokens = 64
            for p, t in fr:
                captions[t] = cm._caption(upscale(str(p), str(DROOT / "data/cache/crafter_up"), a.frame_side))
            cap_txt = "\n".join(f"frame t={t}: {c}" for t, c in sorted(captions.items()))
            fp["bytes"] += len(cap_txt.encode()); fp["tokens"] += vlm.count_text_tokens(cap_txt)
            fp["caption_stats"] = cm.caption_stats
        elif a.baseline == "dense_rag":
            from sono.embed import SiglipEmbedder, TextEmbedder
            from sono.memory import _z
            import numpy as np
            te = TextEmbedder(str(DROOT / "models/all-MiniLM-L6-v2"))
            ie = SiglipEmbedder(str(DROOT / "models/siglip2-base-patch16-384"))
            T = te.encode(tl_lines)
            frame_of = {int(s["t"]): frames_dir / s["frame"] for s in steps if s.get("frame")}
            ups = [upscale(str(frame_of[int(s["t"])]), str(DROOT / "data/cache/crafter_up"), a.frame_side) for s in steps]
            I = ie.encode_images(ups)
            fp["images"] = len(ups); fp["bytes"] += sum(os.path.getsize(p) for p, _ in fr) + T.nbytes + I.nbytes
        elif a.baseline in ("summ_rag", "summ_full", "sleep_rag", "sleep_full", "nt_rag", "nt_full"):  # H3 control / H2 sleep cycle / nova tese
            import tempfile
            from sono.data import Unit
            from sono.memory import CaptionOnlyMemory
            from sono.summary import SummaryBudget, SummaryMemory
            mos = A.build_mosaic_images(fr, cols=a.mosaic_cols, cell=a.mosaic_cell, per_mosaic_max=a.mosaic_per_image)
            mdir = Path(tempfile.mkdtemp()); mos_tok = 0
            for k, b_ in enumerate(mos[: a.mosaic_per_batch]):
                mp = mdir / f"mosaic_{k}.png"; mp.write_bytes(b_); mos_tok += vlm.image_tokens(str(mp))
            frame_of = {int(s["t"]): frames_dir / s["frame"] for s in steps if s.get("frame")}
            cache_cap = tempfile.mkdtemp() if a.fake_vlm else str(DROOT / "data/cache/captions")
            cm = CaptionOnlyMemory(vlm, cache_dir=cache_cap)
            cm.CAPTION_PROMPT = CRAFTER_CAPTION_PROMPT; cm.caption_tokens = 64
            units, ftok = [], []
            for ln, s_ in zip(tl_lines, steps):
                t = int(s_["t"]); ip = []
                if t in frame_of and frame_of[t].exists():
                    ip = [upscale(str(frame_of[t]), str(DROOT / "data/cache/crafter_up"), a.frame_side)]
                units.append(Unit(uid=f"t={t}", session_id="trajectory", date="", text=ln, image_paths=ip,
                                  image_ids=[f"frame_t{t}"] * len(ip)))
                ftok.append(vlm.count_text_tokens(ln + "\n") + mos_tok / max(1, len(steps)))  # full-context share (v2)
            te = None
            if a.baseline in ("summ_rag", "sleep_rag", "sleep_full", "nt_rag"):
                from sono.embed import TextEmbedder
                te = TextEmbedder(str(DROOT / "models/all-MiniLM-L6-v2"))
            if a.baseline.startswith("nt_"):
                from sono.indexed import IndexedMemory, make_config
                sm = IndexedMemory(vlm, SummaryBudget(store_ratio=a.store_ratio, chunk_input_tokens=a.chunk_input_tokens),
                                   make_config(a.nt_mechs, a.nt_notes, a.nt_flags), token_budget=a.summ_token_budget,
                                   retrieval=(a.baseline == "nt_rag"), text_emb=te, top_k=a.summ_top_k, captioner=cm,
                                   summary_cache=(tempfile.mkdtemp() if a.fake_vlm else str(DROOT / "data/cache/nt_notes")),
                                   ref_cache=(tempfile.mkdtemp() if a.fake_vlm else str(DROOT / "data/cache/summaries_v2")))
            elif a.baseline.startswith("sleep"):
                from sono.sleep import SleepConfig, SleepMemory
                sm = SleepMemory(vlm, SummaryBudget(store_ratio=a.store_ratio, chunk_input_tokens=a.chunk_input_tokens),
                                 cfg=_abl(SleepConfig(prioritize=not a.sleep_no_prio, graph=not a.sleep_no_graph,
                                                 prune=a.sleep_prune, seed=a.sample_seed, version=a.sleep_version,
                                                 separation=a.sleep_separation), a),
                                 token_budget=a.summ_token_budget, retrieval=(a.baseline == "sleep_rag"), text_emb=te,
                                 top_k=a.summ_top_k, captioner=cm,
                                 summary_cache=(tempfile.mkdtemp() if a.fake_vlm else
                                                str(DROOT / ({"h2v1": "data/cache/sleep_h2", "h2v2": "data/cache/sleep_h2v2"}.get(a.sleep_version, f"data/cache/sleep_{a.sleep_version}")))))
            else:
              sm = SummaryMemory(vlm, SummaryBudget(store_ratio=a.store_ratio, chunk_input_tokens=a.chunk_input_tokens),
                               token_budget=a.summ_token_budget, retrieval=(a.baseline == "summ_rag"), text_emb=te,
                               top_k=a.summ_top_k, captioner=cm,
                               summary_cache=(tempfile.mkdtemp() if a.fake_vlm else str(DROOT / "data/cache/summaries_v2")))
            # v2: T_full must equal the Phase 1 full-context footprint (timeline tokens + mosaic tokens);
            # distribute any rounding remainder so that sum(ftok) == full_context_tokens exactly.
            fc_tokens = vlm.count_text_tokens(timeline) + mos_tok
            ft_int = [int(round(x)) for x in ftok]
            ft_int[-1] += fc_tokens - sum(ft_int)
            sm.store(units, full_tokens=ft_int)
            if hasattr(sm, "cfg"):
                (Path(a.out) / (a.baseline + a.tag)).mkdir(parents=True, exist_ok=True)
                json.dump(dict(notes=sm.summaries, units=[dict(uid=u.uid, text=u.text) for u in units]),
                          open(Path(a.out) / (a.baseline + a.tag) / f"notes_dif{dif}.json", "w"), ensure_ascii=False)
            fp = dict(sm.fp.as_dict()); fp["offline"] = sm.offline_report()
            fp["full_context_tokens"] = vlm.count_text_tokens(timeline) + mos_tok
        store.__exit__()
        # ---------------- answering
        bs = 1 if a.baseline in ("dense_rag", "summ_rag", "sleep_rag", "nt_rag") else a.batch_size
        rows = []
        for b in range(0, len(items), bs):
            batch = items[b:b + bs]
            lines = [A.USER_BATCH_HEADER] + [f"- id={it['qid']} :: {it['qtext']}" for it in batch]
            content = list(prelude[1]["content"])
            info = {}
            if a.baseline == "full_context":
                lines.append("\nContext timeline:\n" + timeline)
                content += [{"type": "text", "text": "\n".join(lines)}] + [{"type": "image", "path": p} for p in mosaic_paths]
            elif a.baseline == "caption_only":
                cap_tl = [f"{ln}; frame_caption: {captions.get(int(s['t']), '')}" for ln, s in zip(tl_lines, steps)]
                lines.append("\nContext timeline:\n" + "\n".join(cap_tl))
                content += [{"type": "text", "text": "\n".join(lines)}]
            elif a.baseline in ("summ_rag", "summ_full", "sleep_rag", "sleep_full", "nt_rag", "nt_full"):
                parts, info = sm.context_parts(batch[0]["qtext"] if bs == 1 else "")
                lines.append("\nContext memory (consolidated notes of the timeline; raw steps and frames were discarded):\n" + parts[0]["text"])
                content += [{"type": "text", "text": "\n".join(lines)}] + list(parts[1:])   # nt: imagens relidas (M3)
            else:
                q = batch[0]["qtext"]
                st = T @ te.encode([q])[0]
                si = I @ ie.encode_texts([q])[0]
                score = 0.5 * _z(st) + 0.5 * _z(si)
                top = sorted(np.argsort(-score)[: a.top_k].tolist())
                info["retrieved_t"] = [int(steps[i]["t"]) for i in top]
                lines.append("\nContext timeline (retrieved steps only):\n" + "\n".join(tl_lines[i] for i in top))
                content += [{"type": "text", "text": "\n".join(lines)}]
                for i in top:
                    content += [{"type": "text", "text": f"\nframe at step {steps[i]['t']}:"}, {"type": "image", "path": ups[i]}]
            g = vlm.chat([prelude[0], {"role": "user", "content": content}], max_tokens=a.max_tokens * len(batch))
            raw = g.text.strip()
            if raw.startswith("```"):
                raw = raw.strip("`").split("\n", 1)[-1] if "\n" in raw else raw
                raw = raw.rsplit("```", 1)[0]
            parsed = A.parse_batch_json(raw)
            if not parsed and bs == 1:  # official schema for a single question is a JSON object
                parsed = []
                for cand in (raw, raw[raw.find("{"): raw.rfind("}") + 1] if "{" in raw else ""):
                    try:
                        o = json.loads(cand)
                    except Exception:
                        continue
                    if isinstance(o, dict):
                        parsed = [dict(id=batch[0]["qid"], answer=str(o.get("answer", "")), explanation=str(o.get("explanation", "")))]
                    elif isinstance(o, list):
                        parsed = A.parse_batch_json(cand)
                    break
            pred_by = {d.get("id", ""): d for d in parsed}
            if bs == 1 and len(parsed) == 1 and batch[0]["qid"] not in pred_by:
                pred_by = {batch[0]["qid"]: parsed[0]}
            for it in batch:
                p = pred_by.get(it["qid"], {})
                pred = A.canonicalize_not_answerable(p.get("answer", ""))
                gold = it["gold"]
                gold_eval = A.canonicalize_not_answerable(gold) if isinstance(gold, str) else gold
                at = it["raw"].get("answer_type") or A.infer_answer_type(gold_eval, pred)
                sc = A.eval_score(gold_eval, pred, at)
                r = dict(id=it["qid"], type=it["raw"].get("type"), template=it["raw"].get("template"), difficulty=dif,
                         question=it["qtext"], gt=gold, answer=gold_eval, pred=pred, answer_type=at, score=sc,
                         call_latency_s=g.latency_s, call_prompt_tokens=g.prompt_tokens, batch_size=len(batch),
                         parsed_ok=bool(p), context=info, raw=g.text[:3000])
                rows.append(r)
            print(f"[{a.baseline}] DIF_{dif} batch {b//bs} lat={g.latency_s:.1f}s ptok={g.prompt_tokens} parsed={len(parsed)}/{len(batch)}", flush=True)
        acc, f1 = A.eval_acc_and_f1(rows)
        results[f"DIF_{dif}"] = dict(n=len(rows), n_total=len(qa_rows), acc=acc, f1=f1,
                                     by_type=A._group_metrics(rows, "type"), footprint=fp, store_s=store.s,
                                     n_calls=(len(rows) + bs - 1) // bs)
        all_rows += rows
    with open(out_root / "predictions.jsonl", "w") as f:
        for r in all_rows:
            f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
    acc, f1 = A.eval_acc_and_f1(all_rows)
    calls = {}
    for r in all_rows:
        calls[(r["difficulty"], r["id"] if r["batch_size"] == 1 else round(r["call_latency_s"], 6))] = r
    lat = [c["call_latency_s"] for c in calls.values()]
    m = dict(benchmark="emembench_crafter", baseline=a.baseline, n_questions=len(all_rows),
             primary_metric="EMemBench acc (ANLS/numeric/list, official eval_score.py)", primary=acc, f1_na_aware=f1,
             by_difficulty=results, n_vlm_calls=len(calls),
             latency_per_call_s=sum(lat) / len(lat) if lat else None,
             latency_per_question_s=sum(lat) / len(all_rows) if all_rows else None,
             mean_prompt_tokens_per_call=(sum(c["call_prompt_tokens"] for c in calls.values()) / len(calls)) if calls else None,
             memory_footprint_total=results[next(iter(results))]["footprint"] if results else None,
             wall_clock_s=time.perf_counter() - t_wall, peak_rss_gb=peak_rss_gb(), peak_mlx_gb=mlx_peak_gb(),
             cost_usd=0.0, trajectory=str(run.relative_to(DROOT)), config=vars(a), env=env_info())
    dump(m, str(out_root / "metrics.json"))
    print(json.dumps({k: m[k] for k in ["baseline", "n_questions", "primary", "f1_na_aware", "latency_per_question_s", "wall_clock_s", "peak_rss_gb"]}))



def _abl(cfg, a):
    """--sleep-ablation NAME (sono.sleep.ABLATIONS) and --sleep-seed on top of the chosen sleep version."""
    from sono.sleep import apply_ablation
    return apply_ablation(cfg, getattr(a, "sleep_ablation", ""), getattr(a, "sleep_seed", None))

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("play"); p.add_argument("--seed", type=int, default=1); p.add_argument("--steps", type=int, default=200)
    p.add_argument("--policy-seed", type=int, default=0)
    g = sub.add_parser("gen"); g.add_argument("--seed", type=int, default=1); g.add_argument("--difficulties", nargs="+", type=int, default=[-1, 50])
    s = sub.add_parser("answer")
    s.add_argument("--seed", type=int, default=1); s.add_argument("--difficulties", nargs="+", type=int, default=[-1, 50])
    s.add_argument("--baseline", choices=["full_context", "dense_rag", "caption_only", "summ_rag", "summ_full", "sleep_rag", "sleep_full", "nt_rag", "nt_full"], required=True)
    s.add_argument("--nt-mechs", default=""); s.add_argument("--nt-notes", default="leve", choices=["h3", "leve", "idx"]); s.add_argument("--nt-flags", default="")
    s.add_argument("--sleep-ablation", default=""); s.add_argument("--sleep-seed", type=int, default=None)
    s.add_argument("--sleep-no-prio", action="store_true"); s.add_argument("--sleep-no-graph", action="store_true")
    s.add_argument("--sleep-prune", default="priority", choices=["priority", "oldest"]); s.add_argument("--tag", default="")
    s.add_argument("--sleep-version", default="h2v1", choices=["h2v1", "h2v2", "h2v3", "h2v4"])
    s.add_argument("--sleep-separation", default="session", choices=["session", "label"])
    s.add_argument("--store-ratio", type=float, default=0.6); s.add_argument("--chunk-input-tokens", type=int, default=1500)
    s.add_argument("--summ-top-k", type=int, default=3); s.add_argument("--summ-token-budget", type=int, default=16000)
    s.add_argument("--model", default=str(DROOT / "models/Qwen3-VL-4B-Instruct-4bit"))
    s.add_argument("--image-max-side", type=int, default=1536)
    s.add_argument("--frame-side", type=int, default=192)
    s.add_argument("--mosaic-cols", type=int, default=10); s.add_argument("--mosaic-cell", type=int, default=160)
    s.add_argument("--mosaic-per-image", type=int, default=200); s.add_argument("--mosaic-per-batch", type=int, default=10)
    s.add_argument("--batch-size", type=int, default=1, help="official default 8; 1 used because the 4B model does not follow the batched-array schema"); s.add_argument("--top-k", type=int, default=10)
    s.add_argument("--max-tokens", type=int, default=96)
    s.add_argument("--n-per-dif", type=int, default=0); s.add_argument("--sample-seed", type=int, default=0)
    s.add_argument("--out", required=True); s.add_argument("--fake-vlm", action="store_true")
    a = ap.parse_args()
    {"play": cmd_play, "gen": cmd_gen, "answer": cmd_answer}[a.cmd](a)


if __name__ == "__main__":
    main()
