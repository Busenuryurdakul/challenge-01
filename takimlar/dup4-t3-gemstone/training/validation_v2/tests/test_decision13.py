from core.init import UygulamaHatasi
import pytest,json
from algorithms.decision import Engine,load,ROOT
from algorithms.yolo_integration import run
from core.contracts import mesaj_dogrula
from sys import path; path.insert(0,str(ROOT/"edge"))

def frame(t,event='OBSERVE',missing=(),hidden=(),weak=()):
    o=load('examples/observation.json')
    o.update(timestamp_ms=t,frame_id=f'f{t}',decision_point_id=f'T{t}',event_type=event)
    for p in o['parts']:
        i=p['part_id']
        p.update(visibility='VISIBLE',confidence=.9,bbox=[1,1,20,20],gap_mm=None,evidence_id=f'{i}_{t}')
        if i in missing or i in hidden:p.update(bbox=None,confidence=None)
        if i in hidden:p['visibility']='OCCLUDED'
        if i in weak:p['confidence']=.2
    return o

W='washer_1'
C='circlip_1'
B='bearing_1'
req=[W,C]
def demo():
    r=load('tests/fixtures/assembly_recipe_mock.json')
    r['geometry_requirements']=[]
    return Engine(recipe=r)

@pytest.mark.parametrize('mode,codes',[('A',['E01']),('B',['E01']),('C',['E01','E03']),('D',['E01','E03'])])
def test_modes(mode,codes):
    d=Engine(mode).decide(frame(1,missing=[W]),req)
    assert d['error_codes']==codes
    assert d['blocked_actions']

def test_sequence():
    e=demo()
    e.decide(frame(1,missing=[W]),req)
    assert 'E03' in e.decide(frame(2),req)['error_codes']
    e.decide(frame(3,'REMOVE',missing=[C,'cover_1']),req)
    assert e.decide(frame(4,'INSTALL'),req)['error_codes']==[]

def test_closure():
    e=demo()
    assert e.decide(frame(1,'CLOSE'),req)['error_codes']==['E04']
    e.decide(frame(2,'RECHECK'),req)
    d=e.decide(frame(3,'CLOSE',hidden=req),req)
    assert d['error_codes']==[] and d['risk']=='UNVERIFIED'
    assert d['parts'][2]['assembly_state']=='UNKNOWN'

@pytest.mark.parametrize('event',['REMOVE','CHANGE'])
def test_invalidate(event):
    e=demo()
    e.decide(frame(1),req)
    e.decide(frame(2,event),req,affected=[W])
    assert B in e.proof and C not in e.proof
    assert 'E04' in e.decide(frame(3,'CLOSE'),req)['error_codes']

def test_low_score():
    e=demo()
    assert e.decide(frame(1,weak=req),req)['risk']=='UNVERIFIED'
    assert e.decide(frame(2,hidden=req),req)['error_codes']==[]

def test_guard():
    with pytest.raises(ValueError):Engine(recipe=load('configs/assembly_recipe.json'))
    e=Engine()
    e.decide(frame(2),req)
    with pytest.raises(ValueError):e.decide(frame(1),req)
    o=frame(4)
    o['parts'][0]['class_name']='washer'
    with pytest.raises(UygulamaHatasi):e.decide(o,req)
    o=frame(5)
    o['source']='camera'
    with pytest.raises(ValueError):e.decide(o,req)

@pytest.mark.parametrize('gap,expected',[(.5,[]),(.51,['E02'])])
def test_demo_threshold(gap,expected):
    r=load('tests/fixtures/assembly_recipe_mock.json')
    r['verification'].update(status='VERIFIED',tolerances_measured=True)
    r['geometry_requirements'][0].update(status='MEASURED',comparator='lte',tolerance_mm=.5)
    o=frame(1)
    o['parts'][1]['gap_mm']=gap
    assert Engine('B',r).decide(o,[B])['error_codes']==expected
    assert Engine('B').decide(o,[B])['risk']=='UNVERIFIED'

def test_recovery():
    e=demo()
    o=frame(1,missing=[W,C,'cover_1'])
    d=e.decide(o,[W])
    p=e.recover(d)
    assert p.mesaj and p.mesaj['status']=='PLAN_FOUND',p
    mesaj_dogrula('recovery',p.mesaj)
    v=e.verify(p.mesaj,[o],d)
    assert v.mesaj['result']=='UNVERIFIED'
    n=frame(2,"INSTALL",missing=[C,"cover_1"])
    new=e.decide(n,[W])
    result=e.verify(p.mesaj,[o,n],new)
    assert result.mesaj['result']=='SUCCESS',result
    mesaj_dogrula('verification',result.mesaj)

def test_absent_model(monkeypatch):
    import o1_probe as probe
    monkeypatch.setattr(probe,'_onnx_var',lambda:False)
    assert 'v13_onnx_yok' in probe.incele()['eksikler']

def test_circlip_no_invented_operation():
    e=demo()
    d=e.decide(frame(1,missing=[C,'cover_1']),req)
    assert e.recover(d).mesaj['status']=='NO_VALID_PLAN'

def test_gap_missing_no_unearned_close():
    e=Engine()
    e.decide(frame(1),req)
    assert 'E04' in e.decide(frame(2,'CLOSE'),req)['error_codes']
