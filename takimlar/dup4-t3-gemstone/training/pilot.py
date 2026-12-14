from synthetic import generate
from ultralytics import YOLO
from pathlib import Path
import sys,torch
torch.set_num_threads(4)
generate()
model=YOLO(sys.argv[1] if len(sys.argv)>1 else 'yolo11n.pt')
model.train(data=str(Path('synthetic/data.yaml').resolve()),imgsz=320,epochs=14,batch=8,device='cpu',workers=0,freeze=10,plots=False,project=str(Path('runs').resolve()),name='pilot',amp=False,seed=42,close_mosaic=4,mosaic=.25,save=True)
