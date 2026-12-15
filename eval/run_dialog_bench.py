#!/usr/bin/env python3
"""Zero baselines on dialog-style multimodal memory benchmarks (Mem-Gallery, MemEye-MCQ).

One baseline per process (so peak RAM is per baseline). Example:
  python eval/run_dialog_bench.py --benchmark memeye --baseline full_context --n-per-task 6 --out experiments/X/memeye
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# código em ROOT (worktree); dados/modelos/caches em DROOT (SONO_DATA_ROOT; padrão = ROOT). A nova tese usa o projeto principal como
# DROOT para que os caminhos absolutos nas chaves de cache (legendas, notas da H3 v2) coincidam com os das rodadas anteriores.
DROOT = Path(os.environ.get("SONO_DATA_ROOT", str(ROOT)))
sys.path.insert(0, str(ROOT / "src"))

from sono.data import list_tasks, load_task  # noqa: E402
from sono.memory import CaptionOnlyMemory, DenseRAGMemory, FullContextMemory  # noqa: E402
from sono.runtime import Timer, dump, env_info, mlx_peak_gb, peak_rss_gb  # noqa: E402
from sono import scoring  # noqa: E402

BENCH = {
    "memgallery": dict(dialog=DROOT / "data/raw/mem-gallery/data/dialog", image=DROOT / "data/raw/mem-gallery/data/image"),
    "memeye": dict(dialog=DROOT / "data/raw/memeye/data/dialog", image=DROOT / "data/raw/memeye/data/image"),
}
# Mem-Gallery run_bench.py templates (verbatim)
MSG_START = "\nThe retrieved memory contents are as follows:\n"
AGENT_PROMPT = ("\nYour task is to answer the question about the conversation between {speaker_a} and {speaker_b} in a concise manner with the help of memory content.\n"
                "Please only provide the content of the answer, without including introductory phrases like 'answer:'.\n"
                "For questions that require answering a date or time, strictly follow the format and provide a specific date or time whenever possible.\n"
                "Generate answers primarily concise, yet complete enough to accurately answer the questions.\n"
                "The current question is as follows:\n{observation} {format_constraint}\n")
Q_IMG = "\nHere is the attached image of the question:\n"
SHORT_HINT = ("Answer with the shortest phrase that fully answers the question, using the exact names/terms used in the "
              "conversation (not synonyms or scientific names). If the question asks which image, answer only with "
              "image id(s) such as D9:IMG_001. If the memory does not contain the information, answer 'Not mentioned.'\n")


def options_block(question, opts):  # MemEye runner._format_options_block (verbatim logic)
    keys = [k for k in sorted(opts.keys()) if k != "answer"]
    lines = [question, ""] + [f"{k}. {opts[k]}" for k in keys] + ["", f"Answer with ONLY the option letter ({', '.join(keys)}). Do not explain."]
    return "\n".join(lines)


def q_images(qa, task):
    raw = []
    s = qa.get("question_image")
    if isinstance(s, str) and s.strip():
        raw.append(s.strip())
    elif isinstance(s, list):
        raw += [str(x) for x in s if str(x).strip()]
    raw += [str(x) for x in (qa.get("question_images") or [])]
    from sono.data import _resolve
    img_root = str(BENCH[task.benchmark]["image"])
    out = []
    for p in raw:
        if p.startswith("../image/"):
            p = os.path.join(img_root, p[len("../image/"):])
        out.append(_resolve(p, os.path.dirname(task.dialog_path), img_root))
    return out


def build_memory(name, vlm, args):
    if name == "full_context":
        return FullContextMemory(vlm, token_budget=args.token_budget)
    if name == "caption_only":
        return CaptionOnlyMemory(vlm, token_budget=args.token_budget, cache_dir=str(DROOT / "data/cache/captions"))
    if name == "dense_rag":
        from sono.embed import SiglipEmbedder, TextEmbedder
        return DenseRAGMemory(vlm, TextEmbedder(str(DROOT / "models/all-MiniLM-L6-v2")),
                              SiglipEmbedder(str(DROOT / "models/siglip2-base-patch16-384")),
                              top_k=args.top_k, token_budget=args.token_budget)
    if name in ("summ_rag", "summ_full"):  # H3 equal-cost summarization control
        from sono.summary import SummaryBudget, SummaryMemory
        te = None
        if name == "summ_rag":
            from sono.embed import TextEmbedder
            te = TextEmbedder(str(DROOT / "models/all-MiniLM-L6-v2"))
        return SummaryMemory(vlm, SummaryBudget(store_ratio=args.store_ratio, chunk_input_tokens=args.chunk_input_tokens),
                             token_budget=args.summ_token_budget, retrieval=(name == "summ_rag"), text_emb=te,
                             top_k=args.summ_top_k,
                             caption_cache=(tempfile.mkdtemp() if args.fake_vlm else str(DROOT / "data/cache/captions")),
                             summary_cache=(tempfile.mkdtemp() if args.fake_vlm else str(DROOT / "data/cache/summaries_v2")))
    if name in ("sleep_rag", "sleep_full"):  # H2 sleep cycle, same budget as H3 v2
        from sono.embed import TextEmbedder
        from sono.sleep import SleepConfig, SleepMemory
        from sono.summary import SummaryBudget
        te = TextEmbedder(str(DROOT / "models/all-MiniLM-L6-v2"))
        cfg = SleepConfig(prioritize=not args.sleep_no_prio, graph=not args.sleep_no_graph, prune=args.sleep_prune,
                          seed=args.seed, version=args.sleep_version, separation=args.sleep_separation)
        cfg = _abl(cfg, args)
        return SleepMemory(vlm, SummaryBudget(store_ratio=args.store_ratio, chunk_input_tokens=args.chunk_input_tokens),
                           cfg=cfg, token_budget=args.summ_token_budget, retrieval=(name == "sleep_rag"), text_emb=te,
                           top_k=args.summ_top_k,
                           caption_cache=(tempfile.mkdtemp() if args.fake_vlm else str(DROOT / "data/cache/captions")),
                           summary_cache=(tempfile.mkdtemp() if args.fake_vlm else
                                          str(DROOT / ({"h2v1": "data/cache/sleep_h2", "h2v2": "data/cache/sleep_h2v2"}.get(args.sleep_version, f"data/cache/sleep_{args.sleep_version}")))))
    if name in ("nt_rag", "nt_full"):  # nova tese (DESENHO-NOVA-TESE.md): M1-M4 no orçamento da H3 v2
        from sono.embed import TextEmbedder
        from sono.indexed import IndexedMemory, make_config
        from sono.summary import SummaryBudget
        te = TextEmbedder(str(DROOT / "models/all-MiniLM-L6-v2")) if name == "nt_rag" else None
        return IndexedMemory(vlm, SummaryBudget(store_ratio=args.store_ratio, chunk_input_tokens=args.chunk_input_tokens),
                             make_config(args.nt_mechs, args.nt_notes, args.nt_flags), token_budget=args.summ_token_budget,
                             retrieval=(name == "nt_rag"), text_emb=te, top_k=args.summ_top_k,
                             caption_cache=(tempfile.mkdtemp() if args.fake_vlm else str(DROOT / "data/cache/captions")),
                             summary_cache=(tempfile.mkdtemp() if args.fake_vlm else str(DROOT / "data/cache/nt_notes")),
                             ref_cache=(tempfile.mkdtemp() if args.fake_vlm else str(DROOT / "data/cache/summaries_v2")))
    raise ValueError(name)



def _abl(cfg, a):
    """--sleep-ablation NAME (sono.sleep.ABLATIONS) and --sleep-seed on top of the chosen sleep version."""
    from sono.sleep import apply_ablation
    return apply_ablation(cfg, getattr(a, "sleep_ablation", ""), getattr(a, "sleep_seed", None))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--benchmark", choices=list(BENCH), required=True)
    ap.add_argument("--baseline", choices=["full_context", "dense_rag", "caption_only", "summ_rag", "summ_full", "sleep_rag", "sleep_full", "nt_rag", "nt_full"], required=True)
    ap.add_argument("--nt-mechs", default="", help="nova tese: m1,m2,m3,m4 (vazio = controle)")
    ap.add_argument("--nt-notes", default="leve", choices=["h3", "leve", "idx"]); ap.add_argument("--nt-flags", default="")
    ap.add_argument("--sleep-ablation", default=""); ap.add_argument("--sleep-seed", type=int, default=None)
    ap.add_argument("--sleep-no-prio", action="store_true"); ap.add_argument("--sleep-no-graph", action="store_true")
    ap.add_argument("--sleep-prune", default="priority", choices=["priority", "oldest"])
    ap.add_argument("--tag", default="", help="suffix for the output folder (ablations)")
    ap.add_argument("--sleep-version", default="h2v1", choices=["h2v1", "h2v2", "h2v3", "h2v4"])
    ap.add_argument("--sleep-separation", default="session", choices=["session", "label"])
    ap.add_argument("--answer-style", default="default", choices=["default", "short"],
                    help="short: Mem-Gallery prompt asks for the shortest answer, dialogue names and image ids (H2 v2)")
    ap.add_argument("--tasks", nargs="*", default=None, help="task stems; default all")
    ap.add_argument("--n-per-task", type=int, default=0, help="0 = all questions")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--model", default=str(DROOT / "models/Qwen3-VL-4B-Instruct-4bit"))
    ap.add_argument("--image-max-side", type=int, default=384)
    ap.add_argument("--token-budget", type=int, default=24000)
    ap.add_argument("--top-k", type=int, default=10)
    ap.add_argument("--max-tokens", type=int, default=96)
    ap.add_argument("--rotations", type=int, default=4, help="MemEye MCQ rotations to run (official = 4)")
    ap.add_argument("--store-ratio", type=float, default=0.6, help="H3: stored tokens <= ratio * full-memory tokens")
    ap.add_argument("--chunk-input-tokens", type=int, default=1500)
    ap.add_argument("--summ-top-k", type=int, default=3)
    ap.add_argument("--summ-token-budget", type=int, default=16000)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fake-vlm", action="store_true", help="tests only")
    args = ap.parse_args()

    random.seed(args.seed)
    out = Path(args.out) / (args.baseline + args.tag)
    out.mkdir(parents=True, exist_ok=True)
    t_wall = time.perf_counter()
    if args.fake_vlm:
        from sono.vlm import EchoVLM
        vlm = EchoVLM("A")
    else:
        from sono.vlm import MLXVLM
        vlm = MLXVLM(args.model, image_max_side=args.image_max_side, cache_dir=str(DROOT / "data/cache/img"),
                     max_tokens=args.max_tokens)
    ev = scoring.memeye_evaluator()
    mg_sys = scoring.memgallery_prompt("sys_prompt.txt")
    me_sys = scoring.memeye_prompt("sys_prompt_mcq.txt")
    fmt = {"AR": scoring.memgallery_prompt("ar_prompt.txt"), "CD": scoring.memgallery_prompt("cd_prompt.txt"),
           "VS": scoring.memgallery_prompt("vs_prompt.txt")}

    paths = list_tasks(str(BENCH[args.benchmark]["dialog"]), args.benchmark)
    if args.tasks:
        paths = [p for p in paths if Path(p).stem in set(args.tasks)]
    preds_f = open(out / "predictions.jsonl", "w", encoding="utf-8")
    rows, per_task = [], {}
    for p in paths:
        task = load_task(p, str(BENCH[args.benchmark]["image"]), args.benchmark)
        mem = build_memory(args.baseline, vlm, args)
        with Timer() as ts:
            mem.store(task.units)
        idx = list(range(len(task.qas)))
        if args.n_per_task and args.n_per_task < len(idx):
            idx = sorted(random.Random(f"{args.seed}:{task.name}").sample(idx, args.n_per_task))
        name = task.profile.get("name") if args.benchmark == "memgallery" else None
        spk_a = f"user ({name})" if name else "user"
        tq = []
        for i in idx:
            qa = task.qas[i]
            qtext = qa.get("question", "")
            qimgs = q_images(qa, task)
            with Timer() as tr:
                parts, info = mem.context_parts(qtext)
            calls = []
            if args.benchmark == "memgallery":
                cat = str(qa.get("point", "")).upper()
                fc = fmt.get(cat)
                qp = AGENT_PROMPT.format(speaker_a=spk_a, speaker_b="assistant", observation=qtext,
                                         format_constraint=("\n\n" + fc) if fc else "")
                if args.answer_style == "short":
                    qp += SHORT_HINT
                calls.append((None, mg_sys, qp))
            else:
                opts = qa.get("options")
                rots = opts if isinstance(opts, list) else [opts]
                for r in rots[: args.rotations]:
                    calls.append((r, me_sys, options_block(qtext, {k: v for k, v in r.items() if k != "answer"})))
            res = []
            for rot, sysp, qp in calls:
                content = [{"type": "text", "text": MSG_START}] + parts + [{"type": "text", "text": qp}]
                for qi in qimgs:
                    content += [{"type": "text", "text": Q_IMG}, {"type": "image", "path": qi}]
                g = vlm.chat([{"role": "system", "content": sysp}, {"role": "user", "content": content}],
                             max_tokens=args.max_tokens if args.benchmark == "memgallery" else 8)
                r = dict(pred=g.text, latency_s=g.latency_s, prompt_tokens=g.prompt_tokens,
                         gen_tokens=g.generation_tokens, n_images=g.n_images)
                if rot is not None:
                    ch = ev.extract_choice(g.text, valid_keys={k for k in rot if k != "answer"})
                    r.update(choice=ch, gt=rot["answer"], em=float(ch == rot["answer"].strip().upper()))
                res.append(r)
            gt = qa.get("answer", "")
            row = dict(benchmark=args.benchmark, task=task.name, qa_index=i, point=qa.get("point"),
                       question=qtext, gt=gt, retrieval_s=tr.s, context=info, calls=res)
            if args.benchmark == "memgallery":
                pred = res[0]["pred"]
                ex, contains = ev.score_open(pred, str(gt))
                row.update(pred=pred, f1=ev.f1_score(pred, str(gt)), em=float(ex), contains=float(contains),
                           bleu1=ev.bleu_score(pred, str(gt), weights=(1, 0, 0, 0)))
            else:
                ems = [c["em"] for c in res]
                row.update(em=sum(ems) / len(ems), strict=float(all(e == 1.0 for e in ems)),
                           valid=float(all(c["choice"] != "INVALID" for c in res)))
            row["latency_s"] = sum(c["latency_s"] for c in res)
            preds_f.write(json.dumps(row, ensure_ascii=False) + "\n"); preds_f.flush()
            rows.append(row); tq.append(row)
            print(f"[{args.baseline}] {task.name} q{i} em={row['em']:.2f} lat={row['latency_s']:.1f}s ctx~{info['est_context_tokens']}", flush=True)
        if hasattr(mem, "archive") and hasattr(mem, "ledger"):
            (out / "notes").mkdir(exist_ok=True)
            json.dump(dict(ledger=mem.ledger, archive={str(k): dict(uid=v["uid"], n_images=len(v["images"]), gap=v["gap"]) for k, v in mem.archive.items()}),
                      open(out / "notes" / f"{task.name}.nt.json", "w"), ensure_ascii=False)
        if hasattr(mem, "summaries") and getattr(mem, "cfg", None) is not None:
            (out / "notes").mkdir(exist_ok=True)
            json.dump(dict(task=task.name, notes=mem.summaries,
                           units=[dict(uid=u.uid, session_id=u.session_id, image_ids=list(u.image_ids)) for u in task.units]),
                      open(out / "notes" / f"{task.name}.json", "w"), ensure_ascii=False)
        per_task[task.name] = dict(n_questions=len(tq), n_total_questions=len(task.qas), store_s=ts.s,
                                   footprint=mem.fp.as_dict(),
                                   caption_stats=getattr(mem, "caption_stats", None),
                                   offline=(mem.offline_report() if hasattr(mem, "offline_report") else None),
                                   n_units=len(task.units), n_images=sum(len(u.image_paths) for u in task.units))
    preds_f.close()

    def agg(rs, key):
        return sum(r[key] for r in rs) / len(rs) if rs else None
    by_point = defaultdict(list)
    for r in rows:
        pt = r["point"]
        key = pt if isinstance(pt, str) else "".join(x[0] for x in pt) if isinstance(pt, list) else str(pt)
        by_point[key].append(r)
    calls = [c for r in rows for c in r["calls"]]
    metrics = dict(
        benchmark=args.benchmark, baseline=args.baseline, n_questions=len(rows), n_vlm_calls=len(calls),
        primary_metric=("F1 (Mem-Gallery formula)" if args.benchmark == "memgallery" else "debiased MCQ EM over rotations"),
        primary=agg(rows, "f1" if args.benchmark == "memgallery" else "em"),
        em=agg(rows, "em"),
        extra=({"bleu1": agg(rows, "bleu1"), "contains": agg(rows, "contains")} if args.benchmark == "memgallery"
               else {"strict_all_rotations": agg(rows, "strict"), "valid_choice": agg(rows, "valid")}),
        by_point={k: dict(n=len(v), score=agg(v, "f1" if args.benchmark == "memgallery" else "em")) for k, v in sorted(by_point.items())},
        latency_per_question_s=agg(rows, "latency_s"),
        latency_per_call_s=(sum(c["latency_s"] for c in calls) / len(calls)) if calls else None,
        mean_prompt_tokens_per_call=(sum(c["prompt_tokens"] for c in calls) / len(calls)) if calls else None,
        memory_footprint_total={k: sum(t["footprint"][k] for t in per_task.values()) for k in ["items", "images", "bytes", "tokens"]},
        store_time_s=sum(t["store_s"] for t in per_task.values()),
        wall_clock_s=time.perf_counter() - t_wall,
        peak_rss_gb=peak_rss_gb(), peak_mlx_gb=mlx_peak_gb(),
        cost_usd=0.0, per_task=per_task,
        budget_ok_all_tasks=(all(t["offline"].get("budget_ok", True) for t in per_task.values())
                             if per_task and all(t.get("offline") for t in per_task.values()) else None),
        offline_cost_total=({k: sum(t["offline"][k] for t in per_task.values()) for k in
                             ["n_caption_calls", "n_caption_cached", "caption_gen_tokens_cap", "caption_s", "n_consolidation_calls",
                              "consolidation_prompt_tokens", "consolidation_gen_tokens", "consolidation_gen_tokens_cap",
                              "consolidation_s", "n_summary_cached", "full_tokens", "store_token_ceiling", "stored_tokens"]
                             + [k for k in ["header_tokens", "n_notes_trimmed", "n_prototype_calls", "n_replay_calls",
                                            "h3_calls_budget", "h3_gen_tokens_budget", "n_lines_pruned", "n_graph_edges",
                                            "ledger_tokens", "tags_tokens", "tags_dropped", "archive_tokens", "archive_units", "n_ref_cache_miss"]
                                if all(k in t["offline"] for t in per_task.values())]}
                            if per_task and all(t.get("offline") for t in per_task.values()) else None),
        config=vars(args), env=env_info(),
    )
    dump(metrics, str(out / "metrics.json"))
    print(json.dumps({k: metrics[k] for k in ["benchmark", "baseline", "n_questions", "primary", "latency_per_question_s", "wall_clock_s", "peak_rss_gb", "peak_mlx_gb"]}))


if __name__ == "__main__":
    main()
