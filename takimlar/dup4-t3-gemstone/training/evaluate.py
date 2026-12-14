"""Offline CPU check at fixed confidence using one-to-one IoU matching."""
from src.vision.runtime import *
def iou(a,b):
    overlap=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    def area(t):return (t[2]-t[0])*(t[3]-t[1])
    return overlap/(area(a)+area(b)-overlap)
def evaluate():
    s=session('model/pilot.onnx')
    counts={k:np.zeros(3,int) for k in NAMES};times=[]
    images=sorted(Path('synthetic/images/test').glob('*.jpg'))
    assert len(images)==40
    detect(s,cv.imread(str(images[0])))
    for path in images:
        frame=cv.imread(str(path));labels=[]
        for line in Path('synthetic/labels/test',path.stem+'.txt').read_text().splitlines():
            k,x,y,w,h=map(float,line.split())
            labels.append((NAMES[int(k)],np.array([x-w/2,y-h/2,x+w/2,y+h/2])*320))
        start=time.perf_counter();dets=detect(s,frame,.50);times.append(1000*(time.perf_counter()-start))
        for d in sorted(dets,key=lambda x:-x['confidence']):
            score,idx=max([(iou(d['bbox'],b),j) for j,(k,b) in enumerate(labels) if k==d['name']],default=(0,None))
            if score>=.5:labels.pop(idx);counts[d['name']][0]+=1
            else:counts[d['name']][1]+=1
        for k,_ in labels:counts[k][2]+=1
    report={'frames':len(times),'median_ms':float(np.median(times)),'p95_ms':float(np.percentile(times,95))}
    counts['micro']=sum(counts.values())
    for k,(a,b,c) in counts.items():report[k]=dict(tp=int(a),fp=int(b),fn=int(c),f1=float(2*a/max(1,2*a+b+c)),recall=float(a/max(1,a+c)))
    Path('results/fixed.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':evaluate()
