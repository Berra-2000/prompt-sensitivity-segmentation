import tempfile, unittest, json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from PIL import Image
from src.experiment import P, PILOT, MODELS, plan, authorize, metrics, pair, digest, prompts
from src.analyze import analyze, bootstrap, holm, summarize

class PilotTests(unittest.TestCase):
    def test_budget(self):
        self.assertEqual(plan(),dict(main=38592,mask_pairs=289440,targeted=7236,thresholds=2572,order=18))
        self.assertEqual(len(prompts('thresholds')),4)
        self.assertEqual(len(set(P.values())),16)
        self.assertEqual(len(set(PILOT)),20)

    def test_lock(self):
        args=SimpleNamespace(approved=False,data=True,out=True,model='sam3',split='train',frozen_test=False,arm='main',pilot=False)
        with self.assertRaises(ValueError): authorize(args)
        args.approved=True
        args.split='test'
        with self.assertRaises(ValueError): authorize(args)

    def test_pixel(self):
        x=np.array([1,1,0],bool)
        y=np.array([0,1,1],bool)
        z=np.zeros_like(x)
        self.assertEqual(metrics(x,y)['iou'],1/3)
        self.assertEqual(metrics(x,y)['dice'],.5)
        self.assertEqual(metrics(x,z)['iou'],0)
        self.assertEqual(metrics(z,y)['absent_fp'],1)
        self.assertIsNone(pair(z,z))
        with self.assertRaises(ValueError):metrics(x,x[:2])

    def test_statistics(self):
        scores=dict.fromkeys(P,.8)
        scores['P5']=.4
        self.assertAlmostEqual(summarize(scores)['delta'],-.4)
        rows=[dict(p=q) for q in [.03,.01,.5]]
        holm(rows)
        self.assertEqual([r['p_holm'] for r in rows],[.06,.03,.5])
        self.assertEqual(bootstrap([0,0,0],['a','a','b'],100)['p'],1)

    def test_full_synthetic(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/'test'
            for m in MODELS:
                out=folder/'main'/m
                out.mkdir(parents=True)
                for i in (1,2,3):
                    for k in P:
                        gt=np.array([[1,0],[0,0]],bool)
                        mask=gt.copy()
                        if m=='yoloe' and k=='P5':
                            mask[:]=1
                        png=out/f'{i}_{k}_0.01.png'
                        Image.fromarray(mask.astype('uint8')*255).save(png)
                        r=dict(image_id=i,prompt_id=k,text=P[k],model=m,split='test',status='ok',
                               image_hash=str(i),mask=png.name,mask_hash=digest(png.read_bytes()),**metrics(gt,mask))
                        png.with_suffix('.json').write_text(json.dumps(r))
            result=analyze(folder,expected=3,b=100)
            self.assertEqual(result[1]['mean'],.75)
            self.assertEqual(len((folder/'tables/pairs.csv').read_text().splitlines()),1081)
            png.with_suffix('.json').unlink()
            with self.assertRaises(ValueError):analyze(folder,expected=3,b=100)
