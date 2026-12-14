import json
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
import numpy as np
from src.vision.events import read_events
from src.vision.runtime import observe, gap
from src.vision.decision_demo import Replay

cfg=json.loads(Path('configs/vision.json').read_text())
recipe=json.loads(Path('configs/recipe.demo.json').read_text())
cal=dict(validated=True,strip=[0,0,80,70],size=[320,320],mm_per_px=.1)
det=dict(name='bearing',center=[40,25],bbox=[0,0,80,70],confidence=.98)

class Recheck(unittest.TestCase):
    def test_recheck(self):
        r=Replay(recipe)
        ids=set()
        for i,(event,vis) in read_events('examples/events.jsonl',cfg['slots']).items():
            img=np.zeros((320,320,3),'uint8')
            img[20:28 if i==0 else 25]=255
            rows=observe(img,[det],dict(cfg,calibration=cal),i,i*40,event,vis)
            b=next(x for x in rows if x['part_id']=='B1')
            self.assertEqual(b['gap_mm'],[.8,None,.5][i])
            self.assertNotIn(b['evidence_id'],ids)
            ids.add(b['evidence_id'])
            result=r.step(rows,'B1' if i==1 else None)
            self.assertEqual(result['error_codes'],['E02'] if i==0 else [])
            self.assertEqual('B1' in result['evidence'],i==2)
        with self.assertRaises(ValueError):r.step(rows)

    def test_ambiguous(self):
        img=np.zeros((320,320,3),'uint8')
        for ds in [[det,det],[dict(det,confidence=.3)]]:
            b=observe(img,ds,cfg,0,0,visible={'B1':'VISIBLE'})[1]
            self.assertEqual(b['visibility'],'UNKNOWN')
            self.assertIsNone(b['gap_mm'])

    def test_geometry_grid(self):
        for px in range(4,25):
            img=np.zeros((320,320,3),'uint8')
            img[15:15+px]=255
            self.assertAlmostEqual(gap(img,cal),px/10)
            self.assertIsNone(gap(img[:300],cal))
            img[50:55]=255
            self.assertIsNone(gap(img,cal))

    def test_event_isolation(self):
        line=Path('examples/events.jsonl').read_text().splitlines()[0]
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'events'
            for bad in [line+'\n'+line,json.dumps(dict(json.loads(line),expected=['E02'])),
                        line.replace('B1','bad'),line.replace('VISIBLE','FULL')]:
                p.write_text(bad)
                with self.assertRaises(ValueError):read_events(p,cfg['slots'])
