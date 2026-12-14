"""Capture an unmodified reference frame without overwriting a previous session."""
import cv2 as cv
from pathlib import Path
import argparse
def capture(src,output):
    path=Path(output)
    if path.suffix.lower()!='.png':raise ValueError('PNG required')
    cap=cv.VideoCapture(int(src) if src.isdigit() else src)
    try:
        if not cap.isOpened():raise RuntimeError('source unavailable')
        if src.isdigit():
            cap.set(cv.CAP_PROP_FRAME_WIDTH,1280);cap.set(cv.CAP_PROP_FRAME_HEIGHT,720)
        for _ in range(30 if src.isdigit() else 1):
            ok,im=cap.read()
            if not ok:raise RuntimeError('empty frame')
        encoded,png=cv.imencode('.png',im)
        if not encoded:raise RuntimeError('encode')
        with path.open('xb') as handle:handle.write(png.tobytes())
        print('width, height:', im.shape[1::-1], 'Laplacian variance:',cv.Laplacian(cv.cvtColor(im,cv.COLOR_BGR2GRAY),cv.CV_64F).var())
    finally:cap.release()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('png')
    a=p.parse_args();capture(a.source,a.png)
