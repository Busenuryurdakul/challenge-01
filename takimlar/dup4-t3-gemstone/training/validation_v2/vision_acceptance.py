"""Yerel geliştirme deneyleri. Gerçek montaj kabul ölçümü değildir."""
import csv,json,cv2,numpy as np
from pathlib import Path
from vision.runtime import gap,NAMES
from vision.bridge import OnnxGozlem
from vision.verify_scale import verify
from algorithms.decision import Engine
from core.contracts import mesaj_dogrula

def scores():
    with open('results/class_scores.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['model','set','case','class','tp','fp','fn','precision','recall','f1'])
        for model in ['pilot','robust']:
            for group in ['original','new']:
                cases=json.load(open(model+'_'+group+'.json'))['results']
                for case,classes in cases.items():
                    for name,r in classes.items():
                        t,p,n=[r[k] for k in ('tp','fp','fn')]
                        out.writerow([model,group,case,name,t,p,n,t/max(t+p,1),t/max(t+n,1),2*t/max(2*t+p+n,1)])

def geometry():
    cfg={'size':[320,320],'calibration':dict(size=[320,320],mm_per_px=.05,strip=[60,50,250,220])}
    checks=[dict(size=[320,320],pixels=k,reference_mm=k*.05,frame=str(k)) for k in [100,120,160]]
    cal=verify(cfg,checks,.01)['calibration']
    errors=[]
    for delta in range(5,46):
        for intensity in [100,180,250]:
            a=np.zeros((320,320,3),np.uint8)
            a[90:90+delta]=intensity
            v=gap(a,cal)
            if v is not None:errors.append(abs(v-.05*delta))
    assert gap(a,None) is None and gap(a,dict(cal,validated=False)) is None
    assert gap(np.zeros_like(a),cal) is None
    assert gap(a[:300],cal) is None
    a[160:180]=255
    assert gap(a,cal) is None
    return dict(valid=len(errors),attempts=123,mae_mm=round(float(np.mean(errors)),6),max_mm=round(max(errors),6),rejected_controls=5)

def replay():
    import tempfile
    cfg=json.load(open('configs/vision.json'))
    bridge=OnnxGozlem('model/robust.onnx',cfg)
    paths=sorted(Path('independent/synthetic/images/test').glob('*.jpg'))
    assert len(paths)==40
    totals={m:dict(faults=0,false_accept=0,valid=0,unverified=0) for m in 'AD'}
    with tempfile.TemporaryDirectory() as d:
        video=d+'/replay.avi'
        writer=cv2.VideoWriter(video,cv2.VideoWriter_fourcc(*'MJPG'),10,(320,320))
        assert writer.isOpened()
        for path in paths:writer.write(cv2.imread(str(path)))
        writer.release()
        cap=cv2.VideoCapture(video)
        with open('results/replay.jsonl','w') as f:
            for j,path in enumerate(paths):
                ok,im=cap.read()
                assert ok
                o=bridge.message(im,sid=f'sim{j}',index=j,ms=j*100,point='T04',visibility=dict.fromkeys(cfg['slots'],'VISIBLE'))
                mesaj_dogrula('observation',o)
                print(json.dumps(o),file=f)
                decisions={m:Engine(m).decide(o,[n+'_1' for n in NAMES]) for m in totals}
                labels=(path.parents[2]/'labels/test'/(path.stem+'.txt')).read_text()
                missing=set(range(5))-{int(line.split()[0]) for line in labels.splitlines()}
                for m,d in decisions.items():
                    s=totals[m]
                    s['faults']+=int(bool(missing))
                    s['valid']+=int(d['risk']=='VALID')
                    s['false_accept']+=int(bool(missing) and d['risk']=='VALID')
                    s['unverified']+=int(d['risk']=='UNVERIFIED')
        cap.release()
    return totals
if __name__=='__main__':
    scores()
    results=dict(source='synthetic',geometry=geometry(),video=replay())
    print(results)
    Path('results/acceptance.json').write_text(json.dumps(results,indent=2))
