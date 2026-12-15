"""Synthetic sensitivity study. Known blur kernel, not a production filter."""
import sys
import json
from pathlib import Path
import numpy as np
import cv2 as cv
from vision.runtime import session, detect, NAMES


def restore(img):
    k = cv.getGaussianKernel(15,4)
    pad = cv.copyMakeBorder(img,20,20,20,20,cv.BORDER_REFLECT)
    kernel = np.zeros(pad.shape[:2])
    kernel[:15,:15] = k @ k.T
    h = np.fft.fft2(np.roll(kernel,(-7,-7),(0,1)))
    inv = h.conj()/(abs(h)**2+.003)
    out = np.fft.ifft2(np.fft.fft2(pad,axes=(0,1))*inv[:,:,None],axes=(0,1)).real
    return np.clip(out[20:-20,20:-20],0,255).astype('uint8')


def iou(a,b):
    x,y,r,t = a
    u,v,s,w = b
    overlap = max(0,min(r,s)-max(x,u))*max(0,min(t,w)-max(y,v))
    return overlap/((r-x)*(t-y)+(s-u)*(w-v)-overlap)


def variants(img,gt):
    yield 'clean',img,gt
    blurred = cv.GaussianBlur(img,(15,15),4)
    yield 'blur',blurred,gt
    yield 'known_kernel',restore(blurred),gt
    yield 'dark_45pct',(img*.45).astype('uint8'),gt
    y,x = np.indices(img.shape[:2])
    glow = np.exp(-((x-160-.45*(y-160))/32)**2)
    yield 'glare',np.minimum(img+220*glow[:,:,None],255).astype('uint8'),gt
    yield 'rotate90',cv.rotate(img,cv.ROTATE_90_CLOCKWISE),[(k,[320-t,x,320-y,r]) for k,(x,y,r,t) in gt]
    hidden = img.copy()
    for _,(x,y,r,t) in gt:
        hidden[y:t,x:x+round((r-x)*.35)] = 75
    yield 'occlusion',hidden,gt


def run(root, file=None):
    model = session(file or root/'model/pilot.onnx')
    files = sorted((root/'synthetic/images/test').glob('*.jpg'))
    if not files:
        raise ValueError('No test images')
    result = {}
    for f in files:
        gt = []
        for line in (root/'synthetic/labels/test'/f.with_suffix('.txt').name).read_text().splitlines():
            k,x,y,w,h = map(float,line.split())
            gt.append((NAMES[int(k)],[round(320*v) for v in (x-w/2,y-h/2,x+w/2,y+h/2)]))
        for case,img,boxes in variants(cv.imread(str(f)),gt):
            scores = result.setdefault(case,{n:dict(tp=0,fp=0,fn=0) for n in NAMES})
            pending = list(boxes)
            for d in sorted(detect(model,img,.5),key=lambda d:-d['confidence']):
                name = d['name']
                score,j = max(((iou(b,d['bbox']),i) for i,(n,b) in enumerate(pending) if n==name),default=(0,None))
                if score>=.5:
                    scores[name]['tp']+=1
                    pending.pop(j)
                else:
                    scores[name]['fp']+=1
            for name,_ in pending:
                scores[name]['fn']+=1
    for scores in result.values():
        scores['total'] = {k:sum(row[k] for row in scores.values()) for k in ('tp','fp','fn')}
        for row in scores.values():
            row['recall'] = row['tp']/max(1,row['tp']+row['fn'])
    return dict(frames=len(files),source='synthetic',confidence=.5,iou=.5,results=result)


if __name__=='__main__':
    print(json.dumps(run(Path(sys.argv[1])),indent=2))
