"""V1.3 yerel deney motoru. Bir nesne bir sıralı oturum içindir."""
import json,operator
from pathlib import Path
from core.contracts import mesaj_dogrula
from recovery.recover import kurtar
from recovery.verify import dogrula_plani
from recovery.mcra import uretim_kapisi_acik
ROOT=Path(__file__).resolve().parents[1]
def load(path):
    return json.loads((ROOT/path).read_text())

class Engine:
    def __init__(self,mode='D',recipe=None):
        self.recipe=recipe or load('tests/fixtures/assembly_recipe_mock.json')
        self.mode=mode
        self.demo=self.recipe['role']=='representative'
        if mode not in ('A','B','C','D'):raise ValueError('experiment')
        if not self.demo and not uretim_kapisi_acik(self.recipe):raise ValueError('Unverified production recipe')
        self.ids={p['part_id']:p for p in self.recipe['parts']}
        classes={c['class_id']:c['class_name'] for c in load('configs/class_mapping.json')['classes']}
        if len(self.ids)!=5 or {p['class_id']:p['class_name'] for p in self.ids.values()}!=classes:
            raise ValueError('class mapping')
        self.deps={p['part_id']:p['depends_on'] for p in self.recipe['dependencies']}
        self.proof={}
        self.violations={}
        self.frames=set()
        self.sid=None
        self.time=-1

    def decide(self,o,required,*,affected=None):
        mesaj_dogrula('observation',o)
        json.dumps(o,allow_nan=False)
        if self.demo and o['source']!='representative':raise ValueError('Demo only')
        if self.sid not in (None,o['session_id']) or o['timestamp_ms']<=self.time or o['frame_id'] in self.frames:
            raise ValueError('Session, frame or time')
        rows={p['part_id']:p for p in o['parts']}
        required=set(required)
        if rows.keys()!=self.ids.keys() or len(o['parts'])!=5 or not required or required-self.ids.keys():
            raise ValueError('Parts')
        event=o['event_type']
        proof=self.proof.copy()
        if event in ('REMOVE','CHANGE','INSTALL'):
            dirty=set(affected or self.ids)
            if dirty-self.ids.keys():raise ValueError('Unknown part')
            for _ in self.ids:
                dirty.update([i for i,d in self.deps.items() if dirty.intersection(d)])
            proof={i:v for i,v in proof.items() if i not in dirty}
        findings=[]
        states={}
        parts=[]
        def flag(code,i,why,*refs):
            findings.append(dict(error_code=code,part_id=i,rule_id='rule.'+code+'.'+i,
                explanation=why,evidence_ids=list(dict.fromkeys(rows[j]['evidence_id'] for j in (i,*refs)))))
        for i,p in rows.items():
            if any(p[k]!=self.ids[i][k] for k in ('class_name','class_id')) or p.get('region_id',self.ids[i]['region_id'])!=self.ids[i]['region_id']:
                raise ValueError('Mapping')
            state='UNKNOWN'
            if p['visibility']=='VISIBLE':
                if p['bbox'] is None:
                    state='MISSING'
                    if i in required:flag('E01',i,'Beklenen parça görünür bölgede bulunamadı.')
                elif p['confidence']>=.5:
                    state='FULL'
                    for g in self.recipe['geometry_requirements']:
                        if g['part_id']!=i or self.mode=='A':continue
                        if (p['gap_mm'] is None or g['status']!='MEASURED' or
                            not self.recipe['verification']['tolerances_measured'] or
                            self.recipe['verification']['status']!='VERIFIED'):
                            state='UNKNOWN'
                        elif not {'lte':operator.le,'gte':operator.ge,'eq':operator.eq}[g['comparator']](p['gap_mm'],g['tolerance_mm']):
                            state='PARTIAL'
                            flag('E02',i,'Ölçülen boşluk reçete koşulunu sağlamadı.')
            if state in ('MISSING','PARTIAL') or (p['visibility']=='VISIBLE' and state=='UNKNOWN'):
                proof.pop(i,None)
            states[i]=state
            parts.append(dict(part_id=i,class_name=p['class_name'],class_id=p['class_id'],region_id=self.ids[i]['region_id'],
                visibility=p['visibility'],assembly_state=state,evidence_ids=[p['evidence_id']]))
        complex_mode=self.mode in ('C','D')
        if complex_mode:
            violations=self.violations.copy()
            for _ in self.ids:
                for i,deps in self.deps.items():
                    if any(j not in proof for j in deps):proof.pop(i,None)
            for i,deps in self.deps.items():
                if event=='REMOVE' and states[i]=='MISSING':
                    violations.pop(i,None)
                bad=[j for j in deps if states[j] in ('MISSING','PARTIAL')]
                if states[i]=='FULL' and bad:
                    violations[i]=(bad,[rows[j]['evidence_id'] for j in [i]+bad])
                if i in violations:
                    proof.pop(i,None)
                    previous,refs=violations[i]
                    flag('E03',i,'Sıra ihlali, ön koşul: '+', '.join(previous))
                    findings[-1]['evidence_ids']=refs
            if event=='CLOSE':
                for rule in self.recipe['close_preconditions']:
                    missing=[r['part_id'] for r in rule['required_states'] if r['part_id'] not in proof]
                    if missing:flag('E04',rule['part_id'],'Kapatma öncesinde geçerli kanıt yok: '+', '.join(missing),*missing)
            elif event in ('OBSERVE','RECHECK','INSTALL'):
                for _ in self.ids:
                    for i,s in states.items():
                        if i not in violations and s=='FULL' and all(j in proof for j in self.deps.get(i,[])):
                            proof[i]=(o['timestamp_ms'],rows[i]['evidence_id'])
        codes=sorted({f['error_code'] for f in findings})
        risk='FAULTY' if codes else 'UNVERIFIED' if any(states[i]=='UNKNOWN' or (complex_mode and i not in proof) for i in required) else 'VALID'
        result={k:o[k] for k in ('schema_version','session_id','decision_point_id','frame_id','timestamp_ms')}
        result.update(experiment=self.mode,producer={'A':'yolo','B':'yolo_opencv'}.get(self.mode,'decision_engine'),
            parts=parts,error_codes=codes,findings=findings,risk=risk,
            blocked_actions=[] if risk=='VALID' else [dict(action='CLOSE',part_id='cover_1')])
        mesaj_dogrula('decision',result)
        self.sid=o['session_id']
        self.frames.add(o['frame_id'])
        self.time=o['timestamp_ms']
        if complex_mode:self.violations=violations
        self.proof=proof
        return result

    def recover(self,d):
        if self.mode!='D' or d['experiment']!='D':raise ValueError('D required')
        return kurtar(self.recipe,d,ortam='test' if self.demo else 'production')

    def verify(self,plan,observations,d):
        if self.mode!='D' or d['experiment']!='D':raise ValueError('D required')
        return dogrula_plani(self.recipe,plan,observations,d,ortam='test' if self.demo else 'production')
