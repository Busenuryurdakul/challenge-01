"""Kartta yerel CPU ve TIDL profili. Ham model süresine kamera dahil değildir."""
import sys,json,time,resource,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'edge'))
from o1_probe import incele

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--run',action='store_true')
    parser.add_argument('--camera',type=int,default=0)
    parser.add_argument("--model",choices=["v2","v3"],required=True)
    args=parser.parse_args()
    report=incele()
    if not args.run:
        print(json.dumps(report,indent=2))
        return
    if not report['o1_uzerinde'] or not all(report['izler'].values()):
        raise SystemExit('O1 ortamı doğrulanamadı')
    sys.path.insert(0,"src")
    from vision.runtime import session,prep
    import cv2,numpy as np
    cap=cv2.VideoCapture(args.camera)
    try:
        frames=[]
        for i in range(30):
            ok,img=cap.read()
            if not ok or img is None:raise RuntimeError('Kamera görüntüsü yok')
            frames.append(prep(img)[0])
    finally:
        cap.release()
    results={}
    for mode in ['cpu','tidl']:
        s=session(args.model+'.onnx',mode,directory='artifacts/'+args.model)
        key=s.get_inputs()[0].name
        for x in frames[:5]:s.run(None,{key:x})
        dt=[]
        for x in frames:
            t=time.perf_counter()
            out=s.run(None,{key:x})[0]
            dt.append((time.perf_counter()-t)*1000)
            if out.shape!=(1,9,2100) or not np.isfinite(out).all():raise RuntimeError('Çıktı geçersiz')
        results[mode]=dict(mean_ms=np.mean(dt),p95_ms=np.percentile(dt,95),fps=1000/np.mean(dt))
        if mode=='tidl':
            profile=Path(s.end_profiling())
            events=json.loads(profile.read_text())
            results['profile']=str(profile)
            results['tidl_kernel_events']=sum(e.get('cat')=='Node' and e.get('args',{}).get('provider')=='TIDLExecutionProvider' for e in events)
    results['process_peak_MiB']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
    print(json.dumps(results,indent=2))
    if not results['tidl_kernel_events']:raise SystemExit('TIDL yürütme kanıtı yok')
if __name__=='__main__':main()
