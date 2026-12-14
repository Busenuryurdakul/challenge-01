"""Gerçek YOLO görüntü ve etiketleri için yerel eğitim giriş noktası."""
from pathlib import Path
import sys,hashlib,yaml,cv2,math
from vision.runtime import NAMES

def validate(root):
    seen=set()
    for split in ['train','val','test']:
        images=sorted((root/'images'/split).glob('*'))
        if not images:raise ValueError(split)
        classes=set()
        for p in images:
            im=cv2.imread(str(p))
            if im is None:raise ValueError(p)
            h=hashlib.sha256(im.tobytes()).digest()
            if h in seen:raise ValueError(f'Tekrarlı kare {p}')
            seen.add(h)
            for line in (root/'labels'/split/(p.stem+'.txt')).read_text().splitlines():
                c,x,y,w,b=map(float,line.split())
                if not (c in range(len(NAMES)) and 0<w<=1 and 0<b<=1 and
                        w/2-1e-5<=x<=1-w/2+1e-5 and b/2-1e-5<=y<=1-b/2+1e-5):
                    raise ValueError((p,line))
                classes.add(int(c))
        print(split,len(images),'eksik sınıflar',set(range(len(NAMES)))-classes)
        if split=='train' and len(classes)!=len(NAMES):raise ValueError('Eğitimde eksik sınıf')
if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    validate(root)
    if '--train' in sys.argv:
        from ultralytics import YOLO
        data=dict(path=str(root),names=NAMES,train='images/train',val='images/val',test='images/test')
        Path('physical.yaml').write_text(yaml.safe_dump(data))
        YOLO('model/robust.pt').train(data=str(Path('physical.yaml').resolve()),imgsz=320,epochs=30,patience=7,batch=8,workers=0,seed=414,project='physical_runs',name='real')
