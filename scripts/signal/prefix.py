# mean-pooled hidden state of the first n tokens, for several n, one causal forward pass per text
import json,torch,numpy as np
from transformers import AutoTokenizer,AutoModel
nm='TinyLlama/TinyLlama-1.1B-Chat-v1.0'; tok=AutoTokenizer.from_pretrained(nm,local_files_only=True)
m=AutoModel.from_pretrained(nm,dtype=torch.float16,local_files_only=True).to('mps').eval()
rows=json.load(open('rows.json')); N=[16,32,64,128,256]; out={}
with torch.no_grad():
    for r in rows:
        if r['kind'] not in('human_forum','llm_edit_codex'): continue
        ids=tok(r['text'],return_tensors='pt').input_ids[:,:256].to('mps')
        h=m(ids,output_hidden_states=True).hidden_states[14][0].float()
        c=h.cumsum(0); out[r['id']]=np.stack([(c[min(n,len(h))-1]/min(n,len(h))).cpu().numpy() for n in N])
np.savez('prefix.npz',**out)
