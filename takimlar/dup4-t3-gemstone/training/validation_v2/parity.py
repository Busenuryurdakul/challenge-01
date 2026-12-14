from vision.runtime import prep,session
from ultralytics import YOLO
import torch,numpy as np,cv2,json,glob
torch.set_num_threads(3)
net=YOLO('model/robust.pt').model.cpu().float().eval()
net.fuse(verbose=False)
s=session('model/robust.onnx')
errors=[]
with torch.no_grad():
 for p in sorted(glob.glob('independent/synthetic/images/test/*.jpg'))[:10]:
    x=prep(cv2.imread(p))[0]
    a=net(torch.from_numpy(x))[0].numpy()
    b=s.run(None,{s.get_inputs()[0].name:x})[0]
    assert a.shape==b.shape==(1,9,2100)
    errors.append([float(np.abs(a[:,:4]-b[:,:4]).max()),float(np.abs(a[:,4:]-b[:,4:]).max())])
assert len(errors)==10
xy,score=np.max(errors,axis=0)
print(xy,score)
json.dump(dict(frames=10,max_px=xy,max_score=score),open('parity.json','w'))
assert xy<.01 and score<.001
