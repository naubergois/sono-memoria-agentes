import json, sys, re
from pathlib import Path
A = Path(__file__).resolve().parent
rows = json.load(open(A / "features.json"))
b, v, task, qi = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
r = next(x for x in rows if x["bench"] == b and x["variant"] == v and x["task"].startswith(task) and x["qa_index"] == qi)
N = json.load(open(A / "notes" / f"{b}__{r['task']}.json"))
print("Q:", r["question"], "| gold:", r["gold_txt"], "| clue:", r["clue"], r["clue_sessions"])
for u in N["units"]:
    if u["uid"] in r["clue"]:
        print("  EV", u["uid"], u["session_id"], "|", u["rendered"].replace("\n", " / ")[:700])
for tg in ["h2", "h3"]:
    d = r[tg]; store = N[tg]
    print(f"--- {tg} score={d['score']:.2f}", d.get("chosen_txt") or (d.get("pred") or "")[:300])
    idx = d["retrieved"] if v.endswith("rag") else list(range(len(store)))
    for i in idx:
        n = store[i]; mark = "*" if i in d["ev_notes"] else " "
        sess = n.get("provenance", {}).get("sessions")
        print(f"  {mark}[{i}] units={n['units'][:8]}{'...' if len(n['units'])>8 else ''} sess={sess}\n     " + n["text"].replace("\n", "\n     ")[:1800])
