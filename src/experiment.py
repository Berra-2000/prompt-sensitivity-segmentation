"""Plan offline. Real inference requires explicit approval flags."""
from pathlib import Path
import argparse, hashlib, json, time, itertools, math
import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT/'configs/Laboro_Promptlar_v02.json').read_text())
P = CFG['groups']['all_annotated_tomatoes']
R = CFG['groups']['optional_targeted']
MODELS = ('sam3','dino_sam21','yoloe')
PILOT = CFG['pilot_reference_settings']['image_ids']

def plan():
    n = sum(CFG['splits'].values())
    total = n * len(MODELS)
    return dict(main=total*len(P), mask_pairs=total*math.comb(len(P),2),
                targeted=total*len(R), thresholds=CFG['splits']['train']*4, order=18)

def metrics(gt, pred):
    if gt.shape != pred.shape:
        raise ValueError('Mask size mismatch')
    gt, pred = gt.astype(bool), pred.astype(bool)
    t = int((gt & pred).sum())
    g, a = int(gt.sum()), int(pred.sum())
    return dict(tp=t, fp=a-t, fn=g-t, iou=t/(g+a-t) if g else None,
                dice=2*t/(g+a) if g else None, precision=t/a if a else None,
                recall=t/g if g else None, fp_gt=(a-t)/g if g else None,
                fn_gt=(g-t)/g if g else None, area=a, absent_fp=int(a>0) if not g else None)

def pair(a,b):
    union = int((a|b).sum())
    return int((a&b).sum())/union if union else None

def authorize(args):
    if not args.approved or not args.data or not args.out or not args.model:
        raise ValueError('Specify --approved --data --out --model after supervisor review')
    if args.split=='test' and (not args.frozen_test or args.arm in ['order','thresholds'] or args.pilot):
        raise ValueError('Held-out test locked or incompatible run')

def prompts(arm):
    if arm=='targeted':
        return [(k,v['text'],.01) for k,v in R.items()]
    if arm=='thresholds':
        return [(k,P[k],v) for v in (.1,.25) for k in ('P2','P5')]
    if arm=='order':
        return [(k,P[k],.01) for k in ('P5','P2')]
    return [(k,v,.01) for k,v in P.items()]

def digest(buf):
    return hashlib.sha256(buf).hexdigest()

def run(args):
    authorize(args)
    if args.arm=='thresholds' and args.model!='yoloe':
        raise ValueError('YOLOE only')
    from pycocotools.coco import COCO
    from .models import load
    import torch, importlib.metadata as md
    ann = args.data/'annotations'/f'{args.split}.json'
    coco = COCO(str(ann))
    ids = sorted(coco.getImgIds())
    if len(ids)!=CFG['splits'][args.split]:
        raise ValueError('Unexpected split size')
    cats = {x['name']:x['id'] for x in coco.cats.values()}
    if set(cats)!={v for item in R.values() for v in item['categories']}:
        raise ValueError('Check category mapping')
    if args.pilot:
        ids = PILOT
    if args.arm=='order':
        ids = [27,30,616]
    out = args.out/args.split/args.arm/args.model
    out.mkdir(parents=True,exist_ok=True)
    meta = dict(config=CFG, annotations=digest(ann.read_bytes()),gpu=torch.cuda.get_device_name(0),
                packages={k:md.version(k) for k in ['torch','transformers','ultralytics','pycocotools']},
                code={f.name:digest(f.read_bytes()) for f in sorted((ROOT/'src').glob('*.py'))})
    manifest=out/'manifest.json'
    if manifest.exists() and json.loads(manifest.read_text())!=meta:
        raise ValueError('Changed settings. Pick a fresh output directory')
    manifest.write_text(json.dumps(meta,indent=2))
    torch.manual_seed(42)
    for conf, jobs in itertools.groupby(prompts(args.arm),key=lambda a:a[2]):
        jobs=list(jobs)
        predict=load(args.model,conf)
        for i in ids:
            info=coco.imgs[i]
            path=args.data/args.split/info['file_name']
            fingerprint=digest(path.read_bytes())
            with Image.open(path) as raw:
                image=ImageOps.exif_transpose(raw).convert('RGB')
            if image.size!=(info['width'],info['height']):
                raise ValueError(f'EXIF mismatch {i}')
            annotations=coco.imgToAnns[i]
            for k,text,_ in jobs:
                key=f'{i}_{k}_{conf}'
                png=out/(key+'.png')
                record=out/(key+'.json')
                if record.exists() and png.exists():
                    old=json.loads(record.read_text())
                    if old['image_hash']!=fingerprint:
                        raise ValueError('Source image changed')
                    if old['mask_hash']==digest(png.read_bytes()):
                        continue
                gt=np.zeros((image.height,image.width),bool)
                allowed={cats[c] for c in R[k]['categories']} if k in R else set(cats.values())
                for a in annotations:
                    if a['category_id'] in allowed:
                        gt |= coco.annToMask(a).astype(bool)
                start=time.perf_counter()
                mask,count,details=predict(image,text)
                elapsed=time.perf_counter()-start
                row=dict(split=args.split,model=args.model,image_id=i,prompt_id=k,text=text,
                         model_text=text+'.' if args.model=='dino_sam21' else text,
                         image_hash=fingerprint,mask=png.name,seconds=elapsed,count=count,
                         n_gt=len(annotations),gt_fraction=float(gt.mean()),status='ok',
                         yolo_conf=conf if args.model=='yoloe' else None,**metrics(gt,mask),**details)
                Image.fromarray(mask.astype('uint8')*255).save(png)
                row['mask_hash']=digest(png.read_bytes())
                tmp=record.with_suffix('.tmp')
                tmp.write_text(json.dumps(row))
                tmp.replace(record)
        del predict
        torch.cuda.empty_cache()

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--run',action='store_true')
    for flag in ('approved','frozen-test','pilot'):
        a.add_argument('--'+flag,action='store_true')
    for flag in ('data','out'):
        a.add_argument('--'+flag,type=Path)
    a.add_argument('--model',choices=MODELS)
    a.add_argument('--split',choices=['train','test'],default='train')
    a.add_argument('--arm',choices=['main','order','thresholds','targeted'],default='main')
    args=a.parse_args()
    if args.run:
        run(args)
    else:
        print('Plan only. No inference.',plan())
