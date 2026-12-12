import sys, json, tempfile, pathlib, importlib
root = sys.argv[1]; sys.path[:0] = [root, "tests"]
import sono.sleep, sono.data; print(sono.sleep.__file__, file=sys.stderr)
import test_sleep as T
from sono.sleep import SleepConfig, SleepMemory
out = {}
for ver in ["h2v1", "h2v2", "h2v3"]:
    for name, us in [("img", T._units_img()), ("long", T._units_long_ids())]:
        m = SleepMemory(T._Verbose(), budget=T.SummaryBudget(chunk_input_tokens=150), text_emb=T._Emb(),
                        caption_cache=tempfile.mkdtemp(), summary_cache=tempfile.mkdtemp(), cfg=SleepConfig(version=ver))
        m.store(us)
        qs = ["red thing", "zebra Paris 42", us[23].image_ids[0], "step 3"]
        out[f"{ver}/{name}"] = dict(texts=[s["text"] for s in m.summaries], sel=[m.select(q) for q in qs],
                                     ctx=[m.context_parts(q)[1] for q in qs], off={k: v for k, v in m.offline_report().items() if not k.endswith("_s") and k != "sleep_cfg"})
print(json.dumps(out, sort_keys=True, default=str))
