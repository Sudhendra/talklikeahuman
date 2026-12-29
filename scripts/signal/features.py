import json,re,numpy as np
from sklearn.metrics import roc_auc_score as auc
rows=json.load(open('rows.json')); T=json.load(open('tiny.json')); S=json.load(open('smol.json'))
def style(t):
    w=re.findall(r"[A-Za-z']+",t); s=[x for x in re.split(r'(?<=[.!?])\s+',t) if x.strip()]; L=[len(x.split()) for x in s]; n=len(w)
    lw=[x.lower() for x in w]
    return dict(sent_len=np.mean(L),sent_cv=np.std(L)/np.mean(L),word_len=np.mean([len(x) for x in w]),ttr=len(set(lw[:75]))/len(lw[:75]),
      contractions=100*sum("'" in x for x in w)/n,parens=100*t.count('(')/n,commas=100*t.count(',')/n,emdash=100*(t.count('—')+t.count(' - '))/n,
      lower_start=sum(x[0].islower() for x in s)/len(s),I=100*sum(x=='i' for x in lw)/n)
for r in rows:
    r['f']={**{'T_'+k:v for k,v in T[r['id']].items()},**{'S_'+k:v for k,v in S[r['id']].items()},**style(r['text'])}
K=[k for k in rows[0]['f'] if not k.endswith('_n')]
g=lambda k:[r for r in rows if r['kind']==k]
H=g('human_forum'); E=g('llm_edit_codex'); G=g('ai_from_brief')+g('astra_draft'); R=g('astra_rewrite')
pair={r['fam']:r for r in H}
EM=[r for r in E if r['human']<=20]; EH=[r for r in E if r['human']>=90]
print('n human',len(H),'edits flagged',len(EM),'edits passed',len(EH),'from-brief',len(G),'astra rewrites',len(R))
print(f"{'feature':14s} {'human':>7s} {'edit':>7s} {'brief':>7s} {'astraRW':>7s} | AUC brief/H  edit/H  paired-edit>H  flagged/passed edit")
for k in K:
    v=lambda X:np.array([r['f'][k] for r in X]); a=lambda P,N:auc([1]*len(P)+[0]*len(N),np.r_[v(P),v(N)])
    pr=[r['f'][k]>pair[r['fam']]['f'][k] for r in E if r['fam'] in pair]
    print(f"{k:14s} {np.median(v(H)):7.3f} {np.median(v(E)):7.3f} {np.median(v(G)):7.3f} {np.median(v(R)):7.3f} | {a(G,H):8.2f} {a(E,H):8.2f} {np.mean(pr):10.2f} {a(EM,EH):14.2f}")
