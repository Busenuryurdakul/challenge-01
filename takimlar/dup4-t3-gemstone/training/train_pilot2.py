from pathlib import Path
from ultralytics import YOLO
import torch
root=Path(__file__).resolve().parent
torch.set_num_threads(4)
model=YOLO('yolo11n.pt')
model.train(data=str(root/'data.yaml'),epochs=30,batch=8,imgsz=320,device='cpu',workers=0,freeze=8,optimizer='AdamW',lr0=0.0006,project=str(root.parent/'trial'),name='real2',plots=False,amp=False,seed=42,patience=18,mosaic=0,mixup=0,copy_paste=0,scale=0,translate=0,fliplr=0,hsv_h=0,hsv_s=0,hsv_v=0,auto_augment=None,erasing=0,close_mosaic=0)
