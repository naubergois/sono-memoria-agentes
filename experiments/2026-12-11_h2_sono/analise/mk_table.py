import json
rows=json.load(open('features.json'))
L={}
for k,v in json.load(open('labels.json')).items():
    b,va,t,q=k.rsplit('|',3); L[(b,va,t,int(q))]=v
def ans(d):
    s=' | '.join(dict.fromkeys(d['chosen_txt'])) if d.get('chosen_txt') else (d.get('pred') or '')
    return s.replace('\n',' ').replace('|','/')[:70]
out=[]
for b in ['memeye','memgallery']:
  for v in ['sleep_rag','sleep_full']:
    out.append(f"\n### {b} / {v}\n")
    out.append("| dir | tarefa | q | H2/H3 | pergunta | ouro | resp. H2 | resp. H3 | cat | evidência |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        if r['bench']!=b or r['variant']!=v: continue
        a,c=r['h2']['score'],r['h3']['score']
        if abs(a-c)<1e-9: continue
        k=next(kk for kk in L if kk[0]==b and kk[1]==v and r['task'].startswith(kk[2]) and kk[3]==r['qa_index'])
        cat,ev=L[k]
        cl=lambda s:(s or '').replace('\n',' ').replace('|','/')
        out.append(f"| {'H3>H2' if c>a else 'H2>H3'} | {r['task'].split('_')[0]} | {r['qa_index']} | {a:.2f}/{c:.2f} | {cl(r['question'])[:80]} | {cl(r['gold_txt'])[:45]} | {ans(r['h2'])} | {ans(r['h3'])} | {cat} | {ev.replace('|','/')} |")
open('tabela_casos.md','w').write('\n'.join(out)+'\n')
print(len(out))
