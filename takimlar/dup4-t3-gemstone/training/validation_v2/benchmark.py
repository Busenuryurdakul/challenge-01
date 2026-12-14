import cv2,json,time,resource,sys,numpy as np
from pathlib import Path
from vision.bridge import OnnxGozlem
from check_bridge import check
model=sys.argv[1]
folder='independent/synthetic/images/test'
cfg=json.load(open('configs/vision.json'))
bridge=OnnxGozlem(model,cfg)
dt=[]
with open('observations.jsonl','w') as f:
 for i,p in enumerate(sorted(Path(folder).glob('*.jpg'))):
    img=cv2.imread(str(p))
    if not i:
        for j in range(5):bridge.message(img,sid='warmup',index=j,ms=j*100,point='T04',visibility=dict.fromkeys(cfg['slots'],'VISIBLE'))
    start=time.perf_counter()
    msg=bridge.message(img,sid='synthetic',index=i,ms=i*100,point='T04',visibility=dict.fromkeys(cfg['slots'],'VISIBLE'))
    dt.append(1000*(time.perf_counter()-start))
    print(json.dumps(msg),file=f)
assert len(dt)==40
rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1048576 if sys.platform=='darwin' else 1024)
print(json.dumps(dict(n=len(dt),fps=1000/np.mean(dt),mean_ms=np.mean(dt),p95_ms=np.percentile(dt,95),peak_MiB=rss,bridge=check(model,folder)),indent=2))
