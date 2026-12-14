from synthetic import generate
from pathlib import Path
import numpy as np, cv2 as cv, shutil, hashlib

generate()
generate(Path('independent/synthetic'),seed=80931)
root=Path('synthetic')
rng=np.random.default_rng(818)
y,x=np.indices((320,320))
for split in ('train','val'):
    for f in sorted((root/'images'/split).glob('s*.jpg')):
        img=cv.imread(str(f))
        label=root/'labels'/split/(f.stem+'.txt')
        level=rng.uniform(.7,1.25)
        blurred=cv.GaussianBlur(img,(15,15),rng.uniform(2.2,4.5))
        aug=np.clip(blurred*level+rng.normal(0,1.4,img.shape),0,255).astype('uint8')
        modified=img.astype('float32')
        if rng.random()<.5:
            glow=np.exp(-((x-rng.uniform(45,275)-rng.uniform(-.6,.6)*(y-160))/rng.uniform(14,38))**2)
            modified+=rng.uniform(90,215)*glow[:,:,None]
        else:
            for row in label.read_text().splitlines():
                _,cx,cy,w,h=map(float,row.split())
                left,top=round((cx-w/2)*320),round((cy-h/2)*320)
                width=round(w*320*rng.uniform(.15,.38))
                if rng.random()<.5:left+=round(w*320)-width
                modified[top:top+round(h*320),left:left+width]=rng.uniform(40,130)
        for prefix,a in [('blur',aug),('stress',np.clip(modified,0,255).astype('uint8'))]:
            assert cv.imwrite(str(f.with_name(prefix+f.name)),a)
            shutil.copyfile(label,label.with_name(prefix+label.name))
groups=[]
for d in [root/'images'/s for s in ('train','val','test')]+[Path('independent/synthetic/images/test')]:
    keys=[hashlib.sha256(cv.imread(str(p)).tobytes()).hexdigest() for p in d.glob('*.jpg')]
    assert len(set(keys))==len(keys) and not any(set(keys)&g for g in groups)
    groups.append(set(keys))
    print(d,len(keys))
