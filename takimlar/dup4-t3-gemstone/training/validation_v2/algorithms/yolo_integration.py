"""Yerel V1.3 denemesi. JSONL satırları aynı oturumdan gelmelidir."""
import argparse,json
from algorithms.decision import Engine,load,ROOT
from vision.bridge import OnnxGozlem

def run(inputs,required):
    engines={mode:Engine(mode) for mode in 'ABCD'}
    for o in inputs:
        decisions={k:e.decide(o,required) for k,e in engines.items()}
        plan=engines['D'].recover(decisions['D'])
        yield dict(decisions=decisions,recovery=plan.mesaj,reason=plan.neden,source=o['source'])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--jsonl')
    source.add_argument('--image')
    parser.add_argument('--visible',nargs='*',default=[])
    parser.add_argument('--required',nargs='+',required=True)
    parser.add_argument("--independent",action="store_true")
    a=parser.parse_args()
    if a.image:
        import cv2
        cfg=load('configs/vision.json')
        if set(a.visible)-cfg['slots'].keys():parser.error('Unknown slot')
        img=cv2.imread(a.image)
        if img is None or img.shape[:2]!=(320,320):parser.error('320x320 image required')
        onnx=OnnxGozlem(str(ROOT/'model/robust.onnx'),cfg)
        obs=onnx.message(img,sid='test',index=0,ms=0,point='T04',visibility=dict.fromkeys(a.visible,'VISIBLE'))
        inputs=[obs]
    else:
        inputs=map(json.loads,open(a.jsonl))
    batches=([o] for o in inputs) if a.independent else [inputs]
    for batch in batches:
        for item in run(batch,a.required):print(json.dumps(item,ensure_ascii=False))
