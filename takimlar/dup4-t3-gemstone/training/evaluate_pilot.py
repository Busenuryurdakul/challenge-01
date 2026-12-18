"""DUP4 mil ve rulman pilotunu ayrılmış görüntüler üzerinde ölçer."""
import hashlib
import json
from pathlib import Path
import sys
from ultralytics import YOLO

def overlap(a,b):
    x=max(0,min(a[2],b[2])-max(a[0],b[0]))
    y=max(0,min(a[3],b[3])-max(a[1],b[1]))
    area=lambda box:(box[2]-box[0])*(box[3]-box[1])
    return x*y/(area(a)+area(b)-x*y)

def evaluate(root):
    weights=root/'best.pt'
    model=YOLO(weights)
    assert model.names=={0:'shaft',1:'bearing'}
    files=sorted((root/'images'/'test').glob('*.jpg'))
    assert len(files)==12
    counts={name:dict(tp=0,fp=0,fn=0) for name in model.names.values()}
    for file in files:
        truth=[]
        for line in (root/'labels'/'test'/(file.stem+'.txt')).read_text().splitlines():
            c,x,y,w,h=map(float,line.split())
            truth.append((int(c),[x-w/2,y-h/2,x+w/2,y+h/2]))
        pred=model.predict(file,conf=0.25,iou=0.7,imgsz=320,rect=False,device='cpu',verbose=False)[0]
        for box in sorted(pred.boxes,key=lambda b:float(b.conf.item()),reverse=True):
            cls=int(box.cls.item())
            candidates=[(overlap(box.xyxyn[0].tolist(),b),i) for i,(c,b) in enumerate(truth) if c==cls]
            score,index=max(candidates,default=(0,-1))
            stats=counts[model.names[cls]]
            if score>=0.5:
                stats['tp']+=1
                truth.pop(index)
            else:
                stats['fp']+=1
        for c,_ in truth:
            counts[model.names[c]]['fn']+=1
    metrics=model.val(data=str(root/'data.yaml'),split='test',device='cpu',imgsz=320,
                      batch=1,workers=0,plots=False,project=str(root/'measure'),name='test')
    result=dict(sha256=hashlib.sha256(weights.read_bytes()).hexdigest(),images=len(files),
                map50=float(metrics.box.map50),map50_95=float(metrics.box.map),
                per_class_map50=dict(zip(model.names.values(),map(float,metrics.box.ap50))),
                conf_025_iou_050=counts)
    print(json.dumps(result,indent=2))
    (root/'test_results.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    evaluate(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent)
