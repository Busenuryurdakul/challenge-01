"""Procedural, non-photographic detector sanity check. Not physical evidence."""
import cv2 as cv, numpy as np, json
from pathlib import Path
def generate(root=Path('synthetic'), seed=1401):
    root=Path(root).resolve()
    rng=np.random.default_rng(seed)
    R=rng.integers
    manifest=[]
    for session in range(20):
        split='train' if session<14 else 'val' if session<16 else 'test'
        for d in ('images','labels'): (root/d/split).mkdir(exist_ok=True,parents=True)
        bg=int(R(42,113))
        for j in range(10):
            image=np.full((320,320),bg,np.uint8)
            boxes=[]
            cells=rng.choice(9,5,replace=False)
            for k,i in enumerate(cells):
                if R(10)==0: continue
                x,y=int(i%3*106+R(50,57)),int(i//3*106+R(50,57))
                r=int(R(23,42)); m=int(R(150,222))
                patch=np.zeros((100,100),np.uint8); c=(50,50)
                def disk(a,col): cv.circle(patch,c,round(a*r),col,-1)
                if k==0:
                    cv.rectangle(patch,(50-r,40),(50+r,60),m,-1)
                    cv.rectangle(patch,(35,34),(65,66),m+20,-1)
                    cv.line(patch,(50-r,45),(50+r,45),240,3)
                if k==1:
                    disk(1,m);disk(.85,30);disk(.6,m);disk(.42,0)
                    for t in np.arange(10)*np.pi/5:
                        cv.circle(patch,tuple(np.round(c+.73*r*np.array([np.cos(t),np.sin(t)])).astype(int)),int(.1*r),245,-1)
                if k==2: disk(1,m);disk(.56,0)
                if k==3:
                    cv.ellipse(patch,c,(r-3,r-3),0,31,329,m,6)
                    for sign in [-1,1]:
                        p=(50+round(.77*r),50+sign*round(.46*r))
                        cv.circle(patch,p,6,m,-1);cv.circle(patch,p,2,0,-1)
                if k==4:
                    cv.rectangle(patch,(50-r,50-r),(50+r,50+r),m,-1)
                    disk(.65,m-50);disk(.5,m)
                    for a in [-1,1]:
                        for b in [-1,1]:cv.circle(patch,(50+a*(r-6),50+b*(r-6)),3,20,-1)
                patch=cv.warpAffine(patch,cv.getRotationMatrix2D(c,float(R(360)),1),(100,100))
                v,u=np.where(patch>0); yy,xx=v+y-50,u+x-50
                image[yy,xx]=patch[v,u]
                l,t,w,h=cv.boundingRect(patch)
                boxes.append(f'{k} {(x+l-50+w/2)/320} {(y+t-50+h/2)/320} {w/320} {h/320}')
            im=np.clip(image+rng.normal(0,5,image.shape),0,255).astype('uint8')
            stem=f's{session:02}_{j}'
            cv.imwrite(str(root/'images'/split/(stem+'.jpg')),im)
            (root/'labels'/split/(stem+'.txt')).write_text('\n'.join(boxes))
            manifest.append([stem,session,split,len(boxes)])
    (root/'manifest.json').write_text(json.dumps(manifest))
    (root/'data.yaml').write_text(f'path: {root}\ntrain: images/train\nval: images/val\ntest: images/test\nnames: [shaft, bearing, washer, circlip, cover]\n')
if __name__=='__main__':generate()
