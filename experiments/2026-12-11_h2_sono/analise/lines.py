import json,sys,re
rows=json.load(open('features.json'))
b,v,t,qi=sys.argv[1:5]; qi=int(qi); kws=sys.argv[5].split('|')
r=next(x for x in rows if x['bench']==b and x['variant']==v and x['task'].startswith(t) and x['qa_index']==qi)
N=json.load(open(f"notes/{b}__{r['task']}.json"))
print('Q:',r['question'][:150],'| gold:',r['gold_txt'][:100],'| clue:',r['clue'], r['clue_sessions'])
for u in N['units']:
    if u['uid'] in r['clue']:
        print('  EV',u['uid'],'|',' / '.join(l for l in u['rendered'].split('\n') if l.strip())[:400])
for tg in ['h2','h3']:
    d=r[tg]; store=N[tg]
    print(f"-- {tg} score {d['score']:.2f} ans:", (' | '.join(dict.fromkeys(d['chosen_txt'])) if d.get('chosen_txt') else d.get('pred') or '').replace('\n',' ')[:260])
    ctx=d['retrieved'] if v.endswith('rag') else list(range(len(store)))
    if tg=='h3' and not v.endswith('rag'):
        ctx=[i for i in ctx if i in d['ev_notes']] or ctx
    for i in ctx:
        n=store[i]; mark='*' if i in d['ev_notes'] else ' '
        print(f"  {mark}[{i}] {n.get('kind') or ''} units={','.join(n['units'])[:140]}")
        for ln in n['text'].split('\n'):
            if any(k.lower() in ln.lower() for k in kws) or any(c in ln for c in r['clue']):
                print('       ',ln.strip()[:330])
