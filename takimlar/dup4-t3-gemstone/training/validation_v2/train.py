import torch,shutil,onnx
from ultralytics import YOLO
from pathlib import Path
torch.set_num_threads(4)
net=YOLO('pilot.pt')
assert list(net.names.values())==['shaft','bearing','washer','circlip','cover']
net.train(data=str(Path('synthetic/data.yaml').resolve()),imgsz=320,epochs=7,batch=8,device='cpu',workers=0,freeze=10,plots=False,project=str(Path('runs').resolve()),name='robust',amp=False,seed=414,mosaic=0,save=True,optimizer='AdamW',lr0=.001,warmup_epochs=1,scale=.12,translate=.04,hsv_v=.18,cache='ram')
Path('model').mkdir(exist_ok=True)
shutil.copyfile(net.trainer.best,'model/robust.pt')
net=YOLO('model/robust.pt')
path=net.export(format='onnx',imgsz=320,batch=1,opset=13,dynamic=False,simplify=False,nms=False)
onnx.checker.check_model(str(path))
