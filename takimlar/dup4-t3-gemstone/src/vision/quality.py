"""Ölçüm noktası için netlik denetimi ve en çok iki yeni çekim."""
import cv2
import math
from core.contracts import mesaj_dogrula

def remeasure(bridge,frames,*,sid,point,required,min_focus,source='representative',need_gap=False):
    needed=set(required)
    if not needed or not math.isfinite(min_focus) or min_focus<=0:raise ValueError('quality config')
    history=[]
    last=(-1,-1)
    for index,ms,image,visibility in frames:
        if index<=last[0] or ms<=last[1]:raise ValueError('stale frame')
        last=index,ms
        focus=float(cv2.Laplacian(cv2.cvtColor(image,cv2.COLOR_BGR2GRAY),cv2.CV_64F).var())
        msg=bridge.message(image,sid=sid,index=index,ms=ms,point=point,source=source,
             event='RECHECK' if history else 'OBSERVE',visibility=visibility if focus>=min_focus else {})
        mesaj_dogrula('observation',msg)
        history.append(dict(focus=focus,observation=msg))
        ready={p['part_id'] for p in msg['parts'] if p['visibility']=='VISIBLE' and p['bbox'] and
               p['confidence']>=bridge.config['min_conf']}
        gap_ok=any(p['part_id']=='bearing_1' and p['gap_mm'] is not None for p in msg['parts'])
        if needed<=ready and (not need_gap or gap_ok):return 'READY_FOR_DECISION',history
        if len(history)==3:break
    return 'MANUAL_REVIEW',history
