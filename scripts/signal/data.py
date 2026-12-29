import csv,glob,json,re,os
R=str(__import__('pathlib').Path(__file__).resolve().parents[2])+'/'
rows=[]
def add(id,kind,text,h=None,a=None,s=None,fam=None): rows.append(dict(id=id,kind=kind,text=text.strip(),human=h,ai=a,assisted=s,fam=fam or id))
f=lambda x: None if x in ('',None) else float(x)
for c in sorted(glob.glob(R+'reports/pangram/web-0*.csv')):
    b=os.path.basename(c)[:-4]
    for r in csv.DictReader(open(c)):
        p=R+f'runs/pangram/{b}/{r["family"]}'
        if r['original_human_pct'] and os.path.exists(p+'-original.txt'): add(r['family']+'-o','human_forum',open(p+'-original.txt').read(),f(r['original_human_pct']),0,0,r['family'])
        if r['draft_human_pct'] and os.path.exists(p+'-draft.txt'): add(r['family']+'-d','llm_edit_'+r['generator'],open(p+'-draft.txt').read(),f(r['draft_human_pct']),f(r['draft_ai_pct']),f(r['draft_assisted_pct']),r['family'])
for r in csv.DictReader(open(R+'reports/original30/pangram.csv')):
    p=R+'runs/inkling-original30-v1/pangram-unique/'+r['scan_filename']
    add(r['scan_filename'][:-4],'ai_from_brief' if 'draft' in r['scan_filename'] else 'inkling_v1',open(p).read(),f(r['human_pct']),f(r['ai_pct']),f(r['assisted_pct']),r['scan_filename'][:3])
for p in sorted(glob.glob(R+'runs/astra4/scans/*.json')):
    j=json.load(open(p)); add(j['name'],'astra_draft' if 'draft' in j['name'] else 'astra_rewrite',open(R+f'runs/astra4/texts/{j["name"]}.txt').read(),j['human'],j['ai'],j['assisted'],j['name'][:3])
for r in csv.DictReader(open(R+'reports/replay4/scores.csv')):
    nm=r['case']+{'original':'','continuous':'C','continuing':'C','fresh':'I','isolated':'I'}.get(r['condition'],'?')+('' if r['condition']=='original' else r['round']); p=R+'runs/replay/'+nm+'.txt'
    if os.path.exists(p): add(nm,'astra_replay',open(p).read(),f(r['human_pct']),f(r['ai_pct']),f(r['assisted_pct']),r['case'][:2])
json.dump(rows,open('rows.json','w'))
import collections;print(collections.Counter(r['kind'] for r in rows))
import statistics as S
for k in sorted({r['kind'] for r in rows}):
    x=[r for r in rows if r['kind']==k]; print(k,len(x),'words',S.median(len(r['text'].split()) for r in x),'human%',S.mean(r['human'] for r in x))
