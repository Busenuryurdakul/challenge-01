import sys,cv2 as cv,numpy as np,json,csv,hashlib,argparse
from pathlib import Path
sys.path.insert(0,'src')
from vision.runtime import session,detect,NAMES
from stress_extra import iou,variants
from collections import Counter

def compare(root,out,synthetic=False,roi=None):
    out.mkdir(parents=True,exist_ok=False)
    models={k:session(k+'.onnx') for k in ('v2','v3')}
    if roi:
        regions={v['name']:v['roi'] for v in roi['slots'].values()}
        assert set(regions)==set(NAMES)
        for l,t,r,b in regions.values():
            if not (0<=l<r<=roi['size'][0] and 0<=t<b<=roi['size'][1]):raise ValueError('invalid ROI')
    counts=Counter(); records=[]; hashes=set()
    files=sorted(p for p in (root/'images/test').iterdir() if p.suffix.lower() in ('.png','.jpg','.jpeg'))
    if not files:raise ValueError('No test frames')
    for p in files:
        im=cv.imread(str(p));h,w=im.shape[:2]
        sha=hashlib.sha256(im.tobytes()).hexdigest()
        if sha in hashes:raise ValueError('Duplicate '+p.name)
        hashes.add(sha)
        if roi and roi['size']!=[w,h]:raise ValueError('ROI resolution mismatch')
        gt=[]
        for line in (root/'labels/test'/(p.stem+'.txt')).read_text().splitlines():
            c,x,y,a,b=map(float,line.split())
            if c not in range(5) or not (0<a<=1 and 0<b<=1 and a/2-1e-5<=x<=1-a/2+1e-5 and b/2-1e-5<=y<=1-b/2+1e-5):raise ValueError(line)
            gt.append((NAMES[int(c)],[round(w*(x-a/2)),round(h*(y-b/2)),round(w*(x+a/2)),round(h*(y+b/2))]))
        cases=[(k,i) for k,i,_ in variants(im,gt) if k in ('clean','glare','blur','dark_45pct')] if synthetic else [('glare' if 'glare' in p.stem.lower() else 'other',im)]
        for case,img in cases:
            panels=[];save=False
            for m,s in models.items():
                pending=gt.copy();view=img.copy();events=[]
                for d in sorted(detect(s,img,.5),key=lambda d:-d['confidence']):
                    n=d['name'];box=d['bbox']
                    if roi:
                        l,t,r,b=regions[n];x,y=d['center']
                        if not(l<=x<r and t<=y<b):continue
                    score,j=max(((iou(box,g),j) for j,(k,g) in enumerate(pending) if n==k),default=(0,None))
                    if score>=.5:pending.pop(j)
                    events.append((n,'TP' if score>=.5 else 'FP',box,round(d['confidence'],4)))
                events.extend((n,'FN',g,None) for n,g in pending)
                conflict=any(iou(a[2],b[2])>=.8 for a in events for b in events if a[0]=='washer' and b[0]=='circlip')
                records.append(dict(recheck=conflict,file=p.name,sha256=sha,condition=case,model=m,events=events))
                for n,status,box,conf in events:
                    counts[case,m,n,status]+=1
                    if n!='washer' and not (conflict and n=='circlip'):continue
                    save|=status!='TP'
                    color={'TP':(0,255,0),'FN':(0,0,255),'FP':(0,180,255)}[status]
                    if n=='circlip':
                        cv.putText(view,'RECHECK: circlip + washer',(5,h-10),0,.52,(0,255,255),2)
                        continue
                    cv.rectangle(view,tuple(box[:2]),tuple(box[2:]),color,2)
                    cv.putText(view,status+(f' {conf:.2f}' if conf else ''),(box[0],max(15,box[1]-3)),0,.5,color,2)
                view=cv.copyMakeBorder(view,28,0,0,0,cv.BORDER_CONSTANT)
                cv.putText(view,m.upper()+' '+case+' '+('synthetic' if synthetic else 'camera'),(6,20),0,.55,(255,255,255),1)
                panels.append(view)
            if save:assert cv.imwrite(str(out/(case+'_'+p.stem+'.jpg')),np.hstack(panels))
    (out/'frames.json').write_text(json.dumps(records))
    with (out/'scores.csv').open('w') as f:
        writer=csv.writer(f);writer.writerow(['case','model','class','TP','FP','FN','precision','recall','F1'])
        for case in sorted({r['condition'] for r in records}):
            for m in models:
                for n in NAMES:
                    t,p,q=[counts[case,m,n,k] for k in ['TP','FP','FN']]
                    writer.writerow([case,m,n,t,p,q,t/(t+p) if t+p else '',t/(t+q) if t+q else '',2*t/(2*t+p+q) if 2*t+p+q else ''])
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('root',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--synthetic',action='store_true');a.add_argument('--roi',type=Path)
    args=a.parse_args()
    compare(args.root,args.out,args.synthetic,json.loads(args.roi.read_text()) if args.roi else None)
