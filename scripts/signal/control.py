import json,glob,torch,numpy as np,random
from transformers import AutoTokenizer,AutoModelForCausalLM
from sklearn.linear_model import LogisticRegression as LR
from sklearn.preprocessing import StandardScaler as SS
from sklearn.pipeline import make_pipeline as mp
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score as auc
nm='TinyLlama/TinyLlama-1.1B-Chat-v1.0'; tok=AutoTokenizer.from_pretrained(nm,local_files_only=True)
m=AutoModelForCausalLM.from_pretrained(nm,dtype=torch.float16,local_files_only=True).to('mps').eval()
D=[json.loads(l) for l in open(glob.glob(__import__('os').path.expanduser('~')+'/.cache/huggingface/hub/datasets--databricks--databricks-dolly-15k/snapshots/*/databricks-dolly-15k.jsonl')[0])]
ok=lambda t:130<=len(t.split())<=350 and t.count('\n-')<3 and t.count('\n1')<1
W=[d['response'] for d in D if d['category'] in('creative_writing','general_qa','open_qa') and ok(d['response'])]; C=sorted({d['context'] for d in D if ok(d['context'])})
random.seed(0); W=random.sample(W,70); C=random.sample(C,70); print('human controls',len(W),len(C))
hs=[];nll=[]
with torch.no_grad():
    for t in W+C:
        ids=tok(t,return_tensors='pt').input_ids[:,:1024].to('mps'); o=m(ids,output_hidden_states=True)
        hs.append(o.hidden_states[11][0].float().mean(0).cpu().numpy())
        nll.append(torch.nn.functional.cross_entropy(o.logits[0,:-1].float(),ids[0,1:]).item())
N=np.stack(hs); np.save('ctrl.npy',N); nll=np.array(nll); a,b=slice(0,70),slice(70,140)
rows=json.load(open('rows.json')); H=np.load('tiny.npy')[:,1]; T=json.load(open('tiny.json'))
k=np.array([r['kind'] for r in rows]); fam=np.array([r['fam'] for r in rows]); y=(k=='llm_edit_codex').astype(int); I=np.where(np.isin(k,['human_forum','llm_edit_codex']))[0]
clf=lambda:mp(SS(),LR(C=0.003,max_iter=2000))
def cv(X,yy,g):
    s=np.zeros(len(yy))
    for p,q in GroupKFold(5).split(X,yy,g): s[q]=clf().fit(X[p],yy[p]).decision_function(X[q])
    return s
s=cv(H[I],y[I],fam[I]); th=np.percentile(s[y[I]==0],95); c=clf().fit(H[I],y[I]); z=c.decision_function(N)
print('FORUM-ONLY probe false positives: dolly written %.2f  wikipedia %.2f'%((z[a]>th).mean(),(z[b]>th).mean()))
ai=np.where(np.isin(k,['ai_from_brief','astra_draft','astra_rewrite']))[0]; za=c.decision_function(H[ai])
print('AI vs other-genre human AUC, forum-only probe: dolly %.3f wiki %.3f'%(auc([0]*70+[1]*len(ai),np.r_[z[a],za]),auc([0]*70+[1]*len(ai),np.r_[z[b],za])))
# add other-genre humans as negatives, still no from-brief AI in training; score controls out of fold
X=np.r_[H[I],N]; Y=np.r_[y[I],np.zeros(140)]; G=np.r_[fam[I],[f'c{i}' for i in range(140)]]
s=cv(X,Y,G); th=np.percentile(s[Y==0],95); c=clf().fit(X,Y); zc=s[len(I):]
print('MULTI-GENRE probe FPR: forum %.2f dolly %.2f wiki %.2f'%((s[:len(I)][y[I]==0]>th).mean(),(zc[a]>th).mean(),(zc[b]>th).mean()))
for kk in ['ai_from_brief','astra_draft','astra_rewrite','inkling_v1','astra_replay']:
    q=c.decision_function(H[k==kk]); print(f'  {kk:14s} n={len(q)} flagged {(q>th).mean():.2f}  AUC vs dolly+wiki {auc([0]*140+[1]*len(q),np.r_[zc,q]):.3f}')
v=np.array([T[r['id']]['nll'] for r in rows]); print('nll medians: dolly %.2f wiki %.2f forum %.2f AI-from-brief %.2f astra rewrite %.2f'%(np.median(nll[a]),np.median(nll[b]),np.median(v[k=='human_forum']),np.median(v[k=='ai_from_brief']),np.median(v[k=='astra_rewrite'])))
print('low-perplexity AUC, AI vs all human: %.3f'%auc([0]*(140+(k=='human_forum').sum())+[1]*len(ai),-np.r_[nll,v[k=='human_forum'],v[ai]]))
