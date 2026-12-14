import unittest,json,cv2 as cv,numpy as np
from pathlib import Path
from src.vision.runtime import gap,observe,prep
from src.vision.calibrate import scale
from src.vision.decision_demo import Replay
cfg=json.loads(Path('configs/vision.json').read_text())
recipe=json.loads(Path('configs/recipe.demo.json').read_text())
def obs(p='B1',g=.2,e='OBSERVE',i=0,vis='VISIBLE',box=True):
    return [dict(session_id='A',frame_id=i,timestamp_ms=i*100,part_id=p,visibility=vis,bbox=[0,0,10,10] if box else None,confidence=.92 if box else 0,gap_mm=g if p=='B1' else None,event_type=e,evidence_id=f'A-{i}-{p}')]
cases={'E01':[(obs('W1',box=False),None,['W1'])],'E02':[(obs(g=.8),None,[])],'E03':[(obs('C1',e='INSTALL'),'C1',[])],'E04':[(obs('W1',e='CLOSE',vis='OCCLUDED',box=False),None,[])]}
class Test(unittest.TestCase):
    def test_scenarios(self):
        for code,seq in cases.items():
            r=Replay(recipe)
            for a in seq:result=r.step(*a)
            self.assertEqual(result['error_codes'],[code])
    def test_alternatives(self):
        for order in [('W1','C1'),('C1','W1')]:
            r=Replay(recipe);r.step(obs(g=.5))
            for i,p in enumerate(order,1):self.assertFalse(r.step(obs(p,e='INSTALL',i=i),p)['error_codes'])
            self.assertFalse(r.step(obs('K1',e='CLOSE',i=3))['error_codes'])
            r.step(obs('W1',e='CHANGE',i=4),'W1')
            self.assertEqual(r.step(obs('K1',e='CLOSE',i=5))['error_codes'],['E04'])
    def test_unknown(self):
        self.assertEqual(Replay(recipe).step(obs(g=None))['inspect'],['B1'])
        self.assertFalse(Replay(recipe).step(obs('C1',box=False))['error_codes'])
    def test_geometry(self):
        f=np.zeros((320,320,3),'uint8')
        cal=dict(validated=True,strip=[0,0,80,70],size=[320,320],mm_per_px=scale([(0,0),(0,100)],10))
        self.assertIsNone(gap(f,cal));f[20:28]=255
        self.assertAlmostEqual(gap(f,cal),.8)
        self.assertIsNone(gap(f,None))
        self.assertEqual(prep(f[:160])[1],(0,80,1.,1.))
        self.assertTrue(all(o['visibility']=='UNKNOWN' for o in observe(f,[],cfg,0,0)))
    def test_contract(self):
        import jsonschema
        schema=json.loads(Path('schemas/observation.schema.json').read_text())
        for steps in cases.values():
            for rows,_,_ in steps:
                for row in rows:jsonschema.validate(row,schema)
if __name__=='__main__':
    for k,seq in cases.items():
        r=Replay(recipe)
        Path('tests/'+k+'.json').write_text(json.dumps(dict(inputs=seq,output=[r.step(*a) for a in seq]),ensure_ascii=False,indent=2))
    unittest.main()
