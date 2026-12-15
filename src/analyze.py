"""Paired main analysis from completed records. No model dependencies."""
import csv, json, sys, itertools
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image
from .experiment import CFG, MODELS, P, metrics, digest

def write(path, rows):
    with path.open('w',newline='') as file:
        w=csv.DictWriter(file,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def bootstrap(x, groups=None, b=50000):
    x=np.asarray(x,float)
    if not np.isfinite(x).all() or len(x)<2:
        raise ValueError('Incomplete paired scores')
    if groups is None:
        groups=np.arange(len(x))
    if len(groups)!=len(x):
        raise ValueError('Group count')
    _, idx=np.unique(groups,return_inverse=True)
    n=np.bincount(idx)
    if len(n)<2:
        raise ValueError('Too few groups')
    sums=np.bincount(idx,weights=x)
    rng=np.random.default_rng(42)
    samples=[]
    for start in range(0,b,500):
        ix=rng.integers(len(n),size=(min(500,b-start),len(n)))
        samples.extend(sums[ix].sum(axis=1)/n[ix].sum(axis=1))
    m=x.mean()
    low,high=np.percentile(samples,[2.5,97.5])
    p=(1+np.count_nonzero(abs(np.array(samples)-m)>=abs(m)))/(b+1)
    return dict(mean=m,low=low,high=high,p=p)

def holm(rows):
    bound=0
    for i,r in enumerate(sorted(rows,key=lambda r:r['p'])):
        bound=max(bound,min(1,(len(rows)-i)*r['p']))
        r['p_holm']=bound

def summarize(scores):
    x=np.array(list(scores.values()),float)
    result=dict(mean=x.mean(),sd=x.std(),worst=x.min(),span=np.ptp(x),
                below_half=int((x<.5).sum()))
    for key,pairs in CFG['paired_contrasts_first_minus_second'].items():
        result[key]=np.mean([scores[a]-scores[b] for a,b in pairs])
    result['delta']=scores['P5']-scores['P2']
    result['the_interaction']=scores['P15']-scores['P13']-result['delta']
    result['context_interaction']=scores['P9']-scores['P7']-result['delta']
    result['fruit_interaction']=scores['P6']-scores['P4']-result['delta']
    result['all_four']=np.mean([scores[a]-scores[b] for a,b in CFG['paired_contrasts_first_minus_second']['all'][:4]])
    return result

def analyze(folder, groupfile=None, expected=None, b=50000):
    split=folder.name
    output=folder/'tables'
    output.mkdir(exist_ok=True)
    data=defaultdict(dict)
    images={}
    records=[]
    for model in MODELS:
        for f in (folder/'main'/model).glob('*_P*.json'):
            r=json.loads(f.read_text())
            i,k=r['image_id'],r['prompt_id']
            if (r['model']!=model or r['split']!=split or r['text']!=P[k]
                or r['status']!='ok' or k in data[model,i]
                or images.setdefault(i,r['image_hash'])!=r['image_hash']):
                raise ValueError(f'Invalid or duplicate record {f}')
            data[model,i][k]=r
            records.append({a:v for a,v in r.items() if a not in ('boxes','scores')})
    if len(images)!=(expected or CFG['splits'][split]):
        raise ValueError('Unexpected image count')
    rows=[]
    ids=[]
    with (output/'pairs.csv').open('w',newline='') as handle:
        writer=csv.writer(handle)
        writer.writerow(['model','image_id','first','second','mask_iou'])
        for i in sorted(images):
            for model in MODELS:
                rec=data[model,i]
                if set(rec)!=set(P):
                    raise ValueError(f'Missing prompts {model} {i}')
                masks={}
                for k,r in rec.items():
                    png=folder/'main'/model/r['mask']
                    if digest(png.read_bytes())!=r['mask_hash']:
                        raise ValueError(f'Corrupt mask {png}')
                    with Image.open(png) as image:
                        masks[k]=np.packbits(np.asarray(image)>0)
                values=[]
                for a,c in itertools.combinations(P,2):
                    inter=int(POPCOUNT[masks[a]&masks[c]].sum())
                    union=rec[a]['area']+rec[c]['area']-inter
                    val=inter/union if union else None
                    writer.writerow([model,i,a,c,val])
                    if union:
                        values.append(val)
                if rec['P2']['iou'] is None:
                    continue
                if model==MODELS[0]:
                    ids.append(i)
                scores={k:rec[k]['iou'] for k in P}
                row=dict(model=model,image_id=i,mask_iou=np.mean(values) if values else None,
                         empty_pairs=120-len(values),**summarize(scores))
                for label,keys in [('pilot',list(P)[:5]),('without_photo',[k for k in P if k not in ('P11','P12')])]:
                    x=[scores[k] for k in keys]
                    row[label+'_sd']=np.std(x)
                    row[label+'_mean']=np.mean(x)
                rows.append(row)
    write(output/'scores.csv',records)
    write(output/'sensitivity.csv',rows)
    groups=None
    if groupfile:
        mapping=json.loads(Path(groupfile).read_text())
        groups=[mapping[str(i)] for i in ids]
    delta={m:np.array([r['delta'] for r in rows if r['model']==m]) for m in MODELS}
    contrasts=[dict(first=a,second=c,n=len(ids),**bootstrap(delta[a]-delta[c],groups,b))
               for a,c in itertools.combinations(MODELS,2)]
    holm(contrasts)
    write(output/'primary.csv',contrasts)
    return contrasts

POPCOUNT=np.array([bin(x).count('1') for x in range(256)],dtype=np.uint8)
if __name__=='__main__':
    print(analyze(Path(sys.argv[1]),*sys.argv[2:]))
