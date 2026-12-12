#!/usr/bin/env python3
"""Per-question features for H2 vs H3 v2 error analysis (no generation)."""
import json, glob, re, os
from pathlib import Path
A = Path(__file__).resolve().parent
ROOT = A.parents[2]
H2 = ROOT / "experiments/2026-12-11_h2_sono"; H3 = ROOT / "experiments/2026-12-11_h3_sumarizacao"
DD = {"memeye": ROOT/"data/raw/memeye/data/dialog", "memgallery": ROOT/"data/raw/mem-gallery/data/dialog"}
STOP = set("the a an of in on at to and or is are was were be it its this that with for from by as which what who where when how did does do there their they he she his her you your i my we our not no yes".split())

def toks(s): return [w for w in re.findall(r"[\w']+", str(s).lower()) if w not in STOP and len(w) > 1]

def cov(need, text):
    need = set(toks(need))
    if not need: return None
    have = set(toks(text)); return len(need & have) / len(need)

notes = {}
for f in glob.glob(str(A / "notes/*.json")):
    d = json.load(open(f)); notes[(f.split('/')[-1].split('__')[0], d["task"])] = d

def load(f): return {(r["task"], r["qa_index"]): r for r in map(json.loads, open(f))}

rows = []
for b in ["memeye", "memgallery"]:
    for v, h3v in [("sleep_rag", "summ_rag"), ("sleep_full", "summ_full")]:
        P2 = load(H2 / b / v / "predictions.jsonl")
        P3 = load(H3 / ("v1" if b == "memgallery" else "") / b / h3v / "predictions.jsonl")
        for key, r2 in P2.items():
            r3 = P3[key]; t = key[0]; N = notes[(b, t)]
            qa = json.load(open(DD[b] / f"{t}.json"))["human-annotated QAs"][key[1]]
            clue = qa.get("clue") or []
            if isinstance(clue, str): clue = [clue]
            clue = [str(c) for c in clue]
            sess = qa.get("session_id") or []
            if isinstance(sess, str): sess = [sess]
            units = {u["uid"]: u for u in N["units"]}
            ev_text = "\n".join(units[c]["rendered"] for c in clue if c in units)
            # gold answer text
            if b == "memeye":
                rots = qa["options"] if isinstance(qa["options"], list) else [qa["options"]]
                gold_txt = rots[0][rots[0]["answer"]]
            else:
                gold_txt = str(qa["answer"])
            out = dict(bench=b, variant=v, task=t, qa_index=key[1], qid=qa.get("question_id"), point=qa.get("point"),
                       question=qa["question"], gt=qa["answer"], gold_txt=gold_txt, clue=clue, clue_found=[c for c in clue if c in units],
                       clue_sessions=sorted({units[c]["session_id"] for c in clue if c in units}), qa_sessions=sess,
                       ev_tokens=len(toks(ev_text)))
            for tag, r, store in [("h2", r2, N["h2"]), ("h3", r3, N["h3"])]:
                retr = r["context"]["retrieved"]
                ctx_notes = [store[i] for i in retr]
                all_txt = "\n".join(n["text"] for n in store)
                ctx_txt = "\n".join(n["text"] for n in ctx_notes)
                note_units = [set(n["units"]) for n in store]
                ev_notes = [i for i, s in enumerate(note_units) if s & set(clue)]
                ctx_has_ev = any(i in retr for i in ev_notes)
                # cross-session mixing in notes that carry the evidence
                mix = []
                for i in ev_notes:
                    n = store[i]
                    ss = set(n.get("provenance", {}).get("sessions") or [units[u]["session_id"] for u in n["units"] if u in units])
                    cs = set(out["clue_sessions"])
                    mix.append(dict(note=i, sessions=sorted(ss), other=len(ss - cs), n_sessions=len(ss)))
                pred = r["calls"][0]["pred"] if b == "memgallery" else None
                d = dict(score=r["em"] if b == "memeye" else r["f1"], retrieved=retr, n_ctx=len(ctx_notes),
                         ctx_tokens=r["context"]["est_context_tokens"], dropped=r["context"]["dropped_units"],
                         ev_notes=ev_notes, ctx_has_ev=ctx_has_ev, mix=mix,
                         gold_in_all=cov(gold_txt, all_txt), gold_in_ctx=cov(gold_txt, ctx_txt),
                         ev_in_all=cov(ev_text, all_txt), ev_in_ctx=cov(ev_text, ctx_txt),
                         pred=pred, ctx_text=ctx_txt)
                if b == "memeye":
                    d.update(choices=[c["choice"] for c in r["calls"]], strict=r["strict"])
                    # option text chosen per rotation
                    rots = qa["options"] if isinstance(qa["options"], list) else [qa["options"]]
                    d["chosen_txt"] = [rots[k].get(c["choice"]) for k, c in enumerate(r["calls"])]
                    d["gold_txt_rots"] = [rot[rot["answer"]] for rot in rots[:len(r["calls"])]]
                out[tag] = d
            rows.append(out)
json.dump(rows, open(A / "features.json", "w"), ensure_ascii=False, indent=1, default=str)
print(len(rows))
