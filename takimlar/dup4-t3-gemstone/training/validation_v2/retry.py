"""Görsel kanıt kontrolü. Montaj kararı vermez."""
from math import isfinite

def measure(read,required,threshold=.5):
    needed=set(required)
    if not needed or not 0<threshold<=1: raise ValueError('required / threshold')
    previous=None
    for attempt in range(1,4):
        msg=read()
        if msg is None:break
        key=(msg['session_id'],msg['decision_point_id'])
        frame=int(msg['frame_id'])
        ms=msg['timestamp_ms']
        if previous and (key!=previous[0] or frame<=previous[1] or ms<=previous[2]):
            return 'MANUAL_REVIEW',attempt
        previous=(key,frame,ms)
        valid=set()
        for p in msg['parts']:
            c=p['confidence']
            if (p['visibility']=='VISIBLE' and p['bbox'] and isinstance(c,(float,int))
                and isfinite(c) and threshold<=c<=1):
                valid.add(p['part_id'])
        if needed<=valid:return 'READY_FOR_DECISION',attempt
    return 'MANUAL_REVIEW',attempt

if __name__=='__main__':
    import json,copy
    items=list(map(json.loads,open('observations.jsonl')))
    part=next(p['part_id'] for p in items[1]['parts'] if p['bbox'])
    for changes in [dict(confidence=.1),dict(visibility='UNKNOWN'),dict(bbox=None)]:
        bad=copy.deepcopy(items[:3])
        for msg in bad:
            for p in msg['parts']:p.update(changes)
        assert measure(iter([bad[0],items[1]]).__next__,[part])==('READY_FOR_DECISION',2)
        assert measure(iter(bad).__next__,[part])==('MANUAL_REVIEW',3)
        assert measure(iter([bad[0],bad[0]]).__next__,[part])==('MANUAL_REVIEW',2)
    print('9/9 OK')
