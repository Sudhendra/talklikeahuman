# token-level statistics under a local LM: rank, logprob, entropy, Fast-DetectGPT curvature
import json,sys,torch,numpy as np
from transformers import AutoTokenizer,AutoModelForCausalLM
name,out=sys.argv[1],sys.argv[2]
tok=AutoTokenizer.from_pretrained(name,local_files_only=True); dev='mps'
m=AutoModelForCausalLM.from_pretrained(name,dtype=torch.float16 if 'Tiny' in name else torch.float32,local_files_only=True).to(dev).eval()
rows=json.load(open('rows.json')); res={}; H=[]
L=m.config.num_hidden_layers
for r in rows:
    ids=tok(r['text'],return_tensors='pt').input_ids[:,:1024].to(dev)
    with torch.no_grad(): o=m(ids,output_hidden_states=True)
    lp=torch.log_softmax(o.logits[0,:-1].float(),-1); y=ids[0,1:]
    t=lp.gather(1,y[:,None])[:,0]; p=lp.exp(); ent=-(p*lp).sum(1); var=(p*lp**2).sum(1)-ent**2
    rank=(lp>t[:,None]).sum(1)
    x=t.cpu().numpy(); e=ent.cpu().numpy(); k=rank.cpu().numpy()
    res[r['id']]=dict(n=len(x),nll=float(-x.mean()),nll_sd=float(x.std()),entropy=float(e.mean()),excess=float((-x-e).mean()),curv=float((t+ent).sum().item()/var.sum().sqrt().item()),top1=float((k==0).mean()),tail100=float((k>=100).mean()),tail1000=float((k>=1000).mean()))
    hs=[o.hidden_states[i][0].float().mean(0).cpu().numpy() for i in (L//3,L//2,2*L//3,L)]; H.append(np.stack(hs))
json.dump(res,open(out+'.json','w')); np.save(out+'.npy',np.stack(H)); print('done',len(res))
