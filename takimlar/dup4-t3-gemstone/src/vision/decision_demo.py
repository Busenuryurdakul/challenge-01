"""Reference integration fixture only. Real state belongs to Karar motoru's decision engine."""
class Replay:
    def __init__(self,recipe):
        self.r=recipe; self.valid=set(); self.sid=None; self.last=-1
    def step(self,rows,target=None,confirmed_absent=()):
        row=rows[0];key=lambda o:(o['session_id'],o['frame_id'],o['timestamp_ms'],o['event_type'])
        if any(key(o)!=key(row) for o in rows):raise ValueError('mixed events')
        sid,frame,ms,event=key(row)
        if self.sid!=sid:self.valid.clear();self.last=-1;self.sid=sid
        if frame<=self.last:raise ValueError('order')
        self.last=frame
        findings=[];unknown=set()
        def add(code,p,reason):
            findings.append(dict(code=code,part_id=p,point=self.r['points'][p],reason=reason))
        if event in ['REMOVE','CHANGE','INSTALL']:
            if target not in self.r['required']:raise ValueError('event target')
            self.valid.discard(target)
            if event=='INSTALL':
                for pre in self.r['before'].get(target,[]):
                    if pre not in self.valid:add('E03',target,f'{pre} ön koşulu doğrulanmadan takma girişimi.')
        for o in rows:
            p=o['part_id']
            if p not in self.r['required']:continue
            if p==target and event in ['REMOVE','CHANGE']:continue
            if o['visibility']!='VISIBLE':
                unknown.add(p);continue
            self.valid.discard(p)
            if not o['bbox']:
                if p in ['W1','C1'] and p in confirmed_absent:
                    add('E01',p,'Görünür bağlantı noktasında yokluk ayrıca doğrulandı.')
                else:unknown.add(p)
            elif o['confidence']<.5:unknown.add(p)
            elif p=='B1' and o['gap_mm'] is None:unknown.add(p)
            elif p=='B1' and o['gap_mm']>self.r['limit_mm']:
                add('E02',p,f"Boşluk {o['gap_mm']} mm, izin verilen {self.r['limit_mm']} mm.")
            else:self.valid.add(p)
        if event=='CLOSE':
            for p in sorted(set(self.r['required'])-self.valid):add('E04',p,'Kapatma için geçerli doğrulama kanıtı yok.')
        return dict(error_codes=sorted({f['code'] for f in findings}),findings=findings,inspect=sorted(unknown),evidence=sorted(self.valid))
