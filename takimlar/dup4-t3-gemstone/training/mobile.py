"""Oracle ROI baseline: no localization, no background class."""
import torch,cv2,json,sys
from pathlib import Path
from torchvision.models import mobilenet_v3_small
def classification_report(y,z,**kwargs):
    return {'accuracy':float((y==z).float().mean()),'n':len(y),'per_class':{str(i):{'n':int((y==i).sum()),'correct':int(((y==i)&(z==i)).sum())} for i in range(5)}}
torch.set_num_threads(3)
torch.manual_seed(42)
m=mobilenet_v3_small()
m.load_state_dict(torch.load(sys.argv[1],weights_only=True,map_location='cpu'))
m.classifier=torch.nn.Identity()
m.eval()
def features(split):
    crops=[]; labels=[]
    for file in sorted(Path('synthetic/images',split).glob('*.jpg')):
        img=cv2.imread(str(file))
        for row in (Path('synthetic/labels',split,file.stem+'.txt')).read_text().splitlines():
            k,x,y,w,h=map(float,row.split())
            roi=img[round((y-h/2)*320):round((y+h/2)*320),round((x-w/2)*320):round((x+w/2)*320)]
            crops.append(cv2.resize(roi,(96,96)));labels.append(int(k))
    x=torch.tensor(__import__('numpy').array(crops)).permute(0,3,1,2).float()/255
    x=(x-torch.tensor([.485,.456,.406])[None,:,None,None])/torch.tensor([.229,.224,.225])[None,:,None,None]
    with torch.no_grad():return torch.cat([m(b) for b in x.split(32)]),torch.tensor(labels)
x,y=features('train');v,z=features('val')
head=torch.nn.Linear(x.shape[1],5)
opt=torch.optim.AdamW(head.parameters(),lr=.01)
best=float('inf')
for epoch in range(120):
    opt.zero_grad();loss=torch.nn.functional.cross_entropy(head(x),y);loss.backward();opt.step()
    val=torch.nn.functional.cross_entropy(head(v),z).item()
    if val<best:
        best=val;state={k:t.clone() for k,t in head.state_dict().items()}
head.load_state_dict(state)
a,b=features('test')
report=classification_report(b,head(a).argmax(1),output_dict=True,zero_division=0)
Path('results/mobile.json').write_text(json.dumps(report,indent=2))
m.classifier=head
torch.onnx.export(m.eval(),torch.zeros(1,3,96,96),'model/mobile_roi.onnx',opset_version=13)
