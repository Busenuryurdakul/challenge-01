import torch,cv2,json,onnx,numpy as np,shutil,sys
from pathlib import Path
from ultralytics import YOLO
from src.vision.runtime import prep,session,detect,NAMES
torch.set_num_threads(3)
root=Path('runs/pilot'); dest=Path('model'); out=Path('results')
shutil.copy(root/'weights/best.pt',dest/'pilot.pt')
shutil.copy(root/'results.csv',out/'epochs.csv')
model=YOLO(dest/'pilot.pt')
assert list(model.names.values())==NAMES
p=model.export(format='onnx',imgsz=320,batch=1,opset=13,dynamic=False,simplify=False,nms=False)
graph=onnx.load(p);onnx.checker.check_model(graph)
s=session(p)
net=model.model.cpu().float().eval()
diff=[];images=sorted(Path('synthetic/images/test').glob('*.jpg'))
for file in images[:5]:
    data,_=prep(cv2.imread(str(file)))
    with torch.no_grad():a=net(torch.from_numpy(data))[0].numpy()
    b=s.run(None,{s.get_inputs()[0].name:data})[0]
    diff.append(float(abs(a-b).max()));np.testing.assert_allclose(a,b,atol=.002,rtol=.0001)
(out/'onnx.json').write_text(json.dumps(dict(errors=diff,operators=sorted({n.op_type for n in graph.graph.node}),shape=list(b.shape)),indent=2))
metrics=YOLO(dest/'pilot.pt').val(data=str(Path('synthetic/data.yaml').resolve()),split='test',device='cpu',workers=0,imgsz=320,batch=8,plots=False,project=str(Path('runs').resolve()),name='evaluation')
report={'all':metrics.results_dict}
for i,k in enumerate(metrics.box.ap_class_index):
    report[NAMES[k]]=dict(zip(['precision','recall','AP50','AP50-95'],map(float,metrics.box.class_result(i))))
    report[NAMES[k]]['F1']=float(metrics.box.f1[i])
(out/'yolo.json').write_text(json.dumps(report,indent=2))
for i,file in enumerate(images[:4]):
    im=cv2.imread(str(file));dets=detect(s,im)
    (out/f'detections{i}.json').write_text(json.dumps(dets,indent=2))
    for d in dets:
        x,y,r,b=d['bbox'];cv2.rectangle(im,(x,y),(r,b),(35,255,130),1)
        cv2.putText(im,d['name']+' %.2f'%d['confidence'],(x,max(10,y-2)),0,.34,(0,255,255),1,cv2.LINE_AA)
    cv2.imwrite(str(out/f'preview{i}.jpg'),im)
