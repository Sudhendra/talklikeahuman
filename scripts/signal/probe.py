import json,numpy as np
from sklearn.linear_model import LogisticRegression as LR
from sklearn.preprocessing import StandardScaler as SS
from sklearn.pipeline import make_pipeline as mp
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score as auc
rows=json.load(open('rows.json')); H=np.load('tiny.npy'); T=json.load(open('tiny.json'))
k=np.array([r['kind'] for r in rows]); fam=np.array([r['fam'] for r in rows]); hum=np.array([r['human'] for r in rows])
clf=lambda:mp(SS(),LR(C=0.003,max_iter=2000))
pr=np.isin(k,['human_forum','llm_edit_codex']); y=(k=='llm_edit_codex').astype(int)
rng=np.random.default_rng(0)
def ci(yy,s,g):
    u=np.unique(g); b=[]; ix={f:np.where(g==f)[0] for f in u}
    for _ in range(500):
        i=np.concatenate([ix[f] for f in rng.choice(u,len(u))]); 
        if len(set(yy[i]))>1: b.append(auc(yy[i],s[i]))
    return np.percentile(b,[2.5,97.5]).round(3)
I=np.where(pr)[0]
def cv(X,y,g):
    s=np.zeros(len(y))
    for a,b in GroupKFold(5).split(X,y,g): s[b]=clf().fit(X[a],y[a]).decision_function(X[b])
    return s
for li,n in enumerate(['1/3','1/2','2/3','last']):
    s=cv(H[I,li],y[I],fam[I]); print('probe layer',n,'human vs edit AUC',round(auc(y[I],s),3),ci(y[I],s,fam[I]))
F=np.array([[v for kk,v in T[r['id']].items() if kk!='n'] for r in rows]); s=cv(F[I],y[I],fam[I]); print('all 8 token-prob stats together',round(auc(y[I],s),3),ci(y[I],s,fam[I]))
# transfer: fit on forum pairs only, score other text; held-out humans from CV
X=H[:,1]; sc=cv(X[I],y[I],fam[I]); c=clf().fit(X[I],y[I]); th=np.percentile(sc[y[I]==0],95)
hs=sc[y[I]==0]
for kk in ['ai_from_brief','astra_draft','astra_rewrite','inkling_v1','astra_replay']:
    z=c.decision_function(X[k==kk]); print(f'{kk:14s} n={len(z)} flagged at 5% human FPR: {(z>th).mean():.2f}  AUC vs held-out human {auc([0]*len(hs)+[1]*len(z),np.r_[hs,z]):.3f}')
P=np.load('prefix.npz')
for j,n in enumerate([16,32,64,128,256]):
    XX=np.stack([P[rows[i]['id']][j] for i in I]); s=cv(XX,y[I],fam[I]); print('first',n,'tokens AUC',round(auc(y[I],s),3),ci(y[I],s,fam[I]))
# which edits does Pangram flag?
E=np.where((k=='llm_edit_codex')&((hum<=20)|(hum>=90)))[0]; yy=(hum[E]<=20).astype(int); s=sc[[list(I).index(e) for e in E]]
print('human-vs-edit probe predicting Pangram flag among edits',round(auc(yy,s),3),ci(yy,s,fam[E]),'n',len(E),'passed',int((1-yy).sum()))
# edit distance / overlap vs Pangram flag
import re
def ng(t,n): w=re.findall(r"[a-z']+",t.lower()); return {tuple(w[i:i+n]) for i in range(len(w)-n+1)}
o={r['fam']:r['text'] for r in rows if r['kind']=='human_forum'}
E=[e for e in E if rows[e]['fam'] in o]; yy=(hum[E]<=20).astype(int)
cont=np.array([len(ng(rows[e]['text'],4)&ng(o[rows[e]['fam']],4))/max(1,len(ng(rows[e]['text'],4))) for e in E]); jac=np.array([len(ng(rows[e]['text'],4)&ng(o[rows[e]['fam']],4))/len(ng(rows[e]['text'],4)|ng(o[rows[e]['fam']],4)) for e in E])
print('share of 4-grams kept from human original -> Pangram pass AUC',round(auc(1-yy,cont),3),ci(1-yy,cont,fam[E]),'median kept: flagged',np.median(cont[yy==1]).round(3),'passed',np.median(cont[yy==0]).round(3))
sft=[json.loads(l) for l in open(str(__import__('pathlib').Path(__file__).resolve().parents[2])+'/'+'data/pangram/sft.jsonl')]
J=[len(ng(a,4)&ng(b,4))/len(ng(a,4)|ng(b,4)) for a,b in ((m['messages'][0]['content'].split('\n\n',1)[1],m['messages'][1]['content']) for m in sft)]
print('v1 training pairs 4-gram Jaccard median',np.median(J).round(3),'share above 0.16:',np.mean(np.array(J)>.16).round(3))
