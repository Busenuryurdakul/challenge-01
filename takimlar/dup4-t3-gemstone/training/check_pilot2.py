from pathlib import Path
from collections import Counter
import hashlib,csv
root=Path(__file__).resolve().parent
seen=set()
for split in ['train','val','test']:
 images={p.stem:p for p in (root/'images'/split).glob('*.jpg')}
 labels={p.stem:p for p in (root/'labels'/split).glob('*.txt')}
 assert images and images.keys()==labels.keys()
 counts=Counter()
 for stem,path in images.items():
  digest=hashlib.sha256(path.read_bytes()).digest()
  assert digest not in seen
  seen.add(digest)
  lines=labels[stem].read_text().splitlines()
  assert lines and len(lines)==len(set(lines))
  for line in lines:
   c,x,y,w,h=map(float,line.split())
   assert c in (0,1) and w>0 and h>0
   assert w/2-1e-6<=x<=1-w/2+1e-6 and h/2-1e-6<=y<=1-h/2+1e-6
   counts[int(c)]+=1
 print(split,len(images),dict(counts))
