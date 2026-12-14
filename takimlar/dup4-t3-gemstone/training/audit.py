"""Check YOLO labels and decoded pixel duplicates before training."""
import hashlib,json,sys
from collections import Counter
from pathlib import Path
import cv2
from src.vision.runtime import NAMES

def audit(root):
    seen={}
    report={}
    for split in ('train','val','test'):
        imgs=root/'images'/split
        labels=root/'labels'/split
        files=sorted(p for p in imgs.iterdir() if p.suffix.lower() in {'.jpg','.jpeg','.png'})
        keys={p.stem for p in files}
        if not files or len(keys)!=len(files) or keys!={p.stem for p in labels.glob('*.txt')}:
            raise ValueError(f'{split}: image/label mismatch')
        counts=Counter()
        for p in files:
            img=cv2.imread(str(p))
            if img is None:raise ValueError(p.name)
            digest=hashlib.sha256(img.tobytes()+str(img.shape).encode()).hexdigest()
            if digest in seen:raise ValueError(f'duplicate: {seen[digest]} and {split}/{p.name}')
            seen[digest]=split+'/'+p.name
            for row in (labels/(p.stem+'.txt')).read_text().splitlines():
                k,*box=row.split()
                x,y,w,h=map(float,box)
                if not (0<=int(k)<len(NAMES) and w>0 and h>0 and
                        -1e-6<=x-w/2<x+w/2<=1.000001 and -1e-6<=y-h/2<y+h/2<=1.000001):
                    raise ValueError(p.name)
                counts[NAMES[int(k)]]+=1
        report[split]=dict(images=len(files),boxes=dict(counts))
    return report

if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1])),indent=2))
