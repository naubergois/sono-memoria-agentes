import json, re, sys, glob, os
rows=json.load(open('features.json'))
STOP=set("the a an of in on at to for and or is was were be it its this that with as by from he she they user assistant his her their what which who when where how did does do are not no yes image picture attached provided shown conversation dialogue based according mentioned".split())
def toks(s): return set(w for w in re.findall(r"[a-z0-9à-ú\-']+", (s or '').lower()) if w not in STOP and len(w)>2)
def ans(d):
    if d.get('chosen_txt'): return ' '.join(dict.fromkeys(d['chosen_txt']))
    return d.get('pred') or ''
def sess_of(uid): return uid.split(':')[0]
cache={}
def notes(b,t):
    k=(b,t)
    if k not in cache: cache[k]=json.load(open(f'notes/{b}__{t}.json'))
    return cache[k]
def line_blocks(text):
    # split note text into lines each tagged with session ids found in it
    out=[]; cur=None
    for ln in text.split('\n'):
        ids=re.findall(r"\b(D\d+|[A-Z]+_S\d+):", ln) + re.findall(r"\b(?:^|\[|\*\*)(S\d+)-R\d", ln)
        if ids: cur=sorted(set(ids))
        out.append((cur,ln))
    return out
def report(r):
    N=notes(r['bench'],r['task'])
    units={u['uid']:u for u in N['units']}
    ev_sess=set(r['clue_sessions'])
    ev_text=' '.join(units[c]['rendered'] for c in r['clue'] if c in units)
    ev_sess = ev_sess or {sess_of(c) for c in r['clue']}
    res={}
    for tg in ['h2','h3']:
        d=r[tg]; store=N[tg]
        a=ans(d)
        wrong=toks(a)-toks(r['gold_txt'])-toks(r['question'])-toks(ev_text)
        src_other=set(); src_same=set(); src_none=set()
        ctx=d['retrieved'] if r['variant'].endswith('rag') else list(range(len(store)))
        for i in ctx:
            for s,ln in line_blocks(store[i]['text']):
                lt=toks(ln)
                for w in wrong & lt:
                    ss={x if x.startswith('D') else None for x in (s or [])}
                    # normalize S7 -> session containing it
                    norm=set()
                    for x in (s or []):
                        if x.startswith('S'):
                            cand=[u for u in ev_sess|set(sum([units[q]['session_id'] and [units[q]['session_id']] for q in []],[]))]
                        norm.add(x)
                    if not s: src_none.add(w); continue
                    (src_same if (set(s)&ev_sess) else src_other).add(w)
        res[tg]=dict(wrong=sorted(wrong), in_other_sess_lines=sorted(src_other), in_same_sess_lines=sorted(src_same), untagged=sorted(src_none))
    return res
if __name__=='__main__':
    b,v,t,qi=sys.argv[1:5]; qi=int(qi)
    r=next(x for x in rows if x['bench']==b and x['variant']==v and x['task'].startswith(t) and x['qa_index']==qi)
    print(r['question'],'| gold:',r['gold_txt'],'| clue sess:',r['clue_sessions'])
    print('H2:',ans(r['h2'])[:300]); print('H3:',ans(r['h3'])[:300])
    print(json.dumps(report(r),ensure_ascii=False,indent=0))
