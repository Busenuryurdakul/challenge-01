"""Offline detector score for the 320 px pilot, not final decision F1."""
import sys,json,time
from pathlib import Path
import cv2 as cv
import numpy as np
from src.vision.runtime import session,detect,NAMES
from training.evaluate import iou

def score(root,out):
    s=session('model/pilot.onnx')
    tp=fp=fn=0
    timings=[]
    for path in sorted((root/'images/test').glob('*.jpg')):
        im=cv.imread(str(path))
        h,w=im.shape[:2]
        start=time.perf_counter()
        pred=detect(s,im,.50)
        timings.append(1000*(time.perf_counter()-start))
        labels=[]
        for line in (root/'labels/test'/(path.stem+'.txt')).read_text().splitlines():
            k,x,y,b,c=map(float,line.split())
            labels.append((NAMES[int(k)],[(x-b/2)*w,(y-c/2)*h,(x+b/2)*w,(y+c/2)*h]))
        for d in sorted(pred,key=lambda o:-o['confidence']):
            a,i=max(((iou(d['bbox'],box),j) for j,(name,box) in enumerate(labels) if name==d['name']),default=(0,None))
            if a>=.5:
                labels.pop(i)
                tp+=1
            else:fp+=1
        fn+=len(labels)
    if not timings:raise ValueError('No test frames')
    out.mkdir(exist_ok=True,parents=True)
    result=dict(metrik_adi='Detection Micro F1@0.50',metrik_degeri=2*tp/max(1,2*tp+fp+fn),ornek_sayisi=len(timings),
                gecikme_p95_ms=float(np.percentile(timings,95)),ek_metrikler=dict(tp=tp,fp=fp,fn=fn))
    (out/'sonuc.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':score(Path(sys.argv[1]),Path(sys.argv[2]))
