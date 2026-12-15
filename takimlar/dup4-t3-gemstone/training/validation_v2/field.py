"""DUP4 yerel veri toplama ve görüntü inceleme."""
from pathlib import Path
import sys,re,cv2 as cv,json,zipfile,time
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from vision.runtime import NAMES,detect,session
from real_train import validate

def label(box,w,h,c):
    x,y,a,b=box
    if not(0<=x<x+a<=w and 0<=y<y+b<=h and c in range(5)):raise ValueError('box')
    return f'{c} {(x+a/2)/w:.8f} {(y+b/2)/h:.8f} {a/w:.8f} {b/h:.8f}'

def audit(root):
    owners={}
    counts={}
    for split in ('train','val','test'):
        counts[split]=[0]*5
        stems=set()
        for p in (root/'images'/split).glob('*'):
            sid,sep,frame=p.stem.partition('__')
            if not sid or not frame or p.stem in stems or p.suffix.lower() not in ('.jpg','.jpeg','.png'):raise ValueError(p)
            if owners.setdefault(sid,split)!=split:raise ValueError('Oturum çakışması '+sid)
            stems.add(p.stem)
            lines=(root/'labels'/split/(p.stem+'.txt')).read_text().splitlines()
            if len(set(lines))!=len(lines):raise ValueError('Tekrarlı etiket '+p.name)
            for line in lines:counts[split][int(line.split()[0])]+=1
        if not stems or stems!={p.stem for p in (root/'labels'/split).glob('*.txt')}:raise ValueError(split)
    validate(root)
    return dict(sessions=owners,boxes=counts)

def main():
    import argparse
    a=argparse.ArgumentParser()
    a.add_argument('mode',choices=['collect','preview','pack','sample'])
    a.add_argument('--source',default='0')
    a.add_argument('--session')
    a.add_argument('--split',choices=['train','val','test'])
    a.add_argument('--root',type=Path,default=Path('physical_v1'))
    args=a.parse_args()
    root=args.root
    if args.mode=='pack':
        report=audit(root)
        print(report)
        with zipfile.ZipFile('physical_v1.zip','x',zipfile.ZIP_DEFLATED) as z:
            for folder in ('images','labels'):
                for s in ('train','val','test'):
                    for p in (root/folder/s).iterdir():
                        if folder=='images' or p.suffix=='.txt':z.write(p,p.relative_to(root))
            z.writestr('summary.json',json.dumps(report))
        return
    if args.mode=='collect':
        if not args.split or not re.fullmatch('[A-Za-z0-9-]+',args.session or ''):a.error('Oturum ve bölüm gerekli')
        if any(p.parent.name!=args.split for p in (root/'images').glob('*/'+args.session+'__*')):a.error('Oturum çakışması')
        for d in ('images','labels'):(root/d/args.split).mkdir(parents=True,exist_ok=True)
    else:model=session('model/robust.onnx')
    cap=cv.VideoCapture('sample.jpg' if args.mode=='sample' else int(args.source) if args.source.isdigit() else args.source)
    try:
        if not cap.isOpened():raise RuntimeError('Kamera veya video açılamadı')
        while True:
            ok,img=cap.read()
            if not ok:break
            h,w=img.shape[:2]
            if args.mode!='collect':
                for d in detect(model,img,.5):
                    x,y,r,b=d['bbox']
                    cv.rectangle(img,(x,y),(r,b),(0,255,255),2)
                    cv.putText(img,'%s %.2f'%(d['name'],d['confidence']),(x,max(y,15)),0,.45,(0,255,255),1)
                cv.putText(img,'PILOT / NO DECISION',(5,h-8),0,.45,(0,255,255),1)
                if args.mode=='sample':
                    assert cv.imwrite('preview.jpg',img)
                    break
            cv.imshow('DUP4',img)
            k=cv.waitKey(30)&255
            if k==ord('q'):break
            if args.mode!='collect' or k!=32:continue
            rows=[]
            for c,name in enumerate(NAMES):
                title=str(c)+' '+name+' | ENTER: box, ESC: next'
                boxes=cv.selectROIs(title,img,showCrosshair=True,fromCenter=False)
                cv.destroyWindow(title)
                rows.extend(label(tuple(map(int,b)),w,h,c) for b in boxes)
            print(rows)
            if input('Etiketleri kaydet? [e] ')!='e':continue
            stem=args.session+'__'+str(time.time_ns())
            if not cv.imwrite(str(root/'images'/args.split/(stem+'.png')),img):raise IOError(stem)
            (root/'labels'/args.split/(stem+'.txt')).write_text('\n'.join(rows))
    finally:
        cap.release()
        cv.destroyAllWindows()
if __name__=='__main__':main()
