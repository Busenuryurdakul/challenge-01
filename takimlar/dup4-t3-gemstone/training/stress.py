from training.evaluate import *
m=session('model/pilot.onnx')
mobile=__import__('onnxruntime').InferenceSession('model/mobile_roi.onnx',providers=['CPUExecutionProvider'])
results={}
for case in ['clean','blur','occlusion']:
    tp=fp=n=good=0
    for f in sorted(Path('synthetic/images/test').glob('*.jpg')):
        img=cv.imread(str(f));gt=[]
        for line in Path('synthetic/labels/test',f.stem+'.txt').read_text().splitlines():
            k,x,y,w,h=map(float,line.split());a,b,r,t=np.rint(np.array([x-w/2,y-h/2,x+w/2,y+h/2])*320).astype(int)
            gt.append((int(k),[a,b,r,t]))
            if case=='occlusion':img[b:t,a:a+round((r-a)*.35)]=75
        if case=='blur':img=cv.GaussianBlur(img,(15,15),4)
        if f.stem=='s16_0':cv.imwrite('results/'+case+'.jpg',img)
        ds=detect(m,img,.5);n+=len(gt)
        for k,box in gt:
            a,b,r,t=box
            crop=cv.resize(img[b:t,a:r],(96,96))
            data=((crop/255-[.485,.456,.406])/[.229,.224,.225]).astype('float32').transpose(2,0,1)[None]
            good+=int(mobile.run(None,{mobile.get_inputs()[0].name:data})[0].argmax()==k)
            match=max([(iou(box,d['bbox']),j) for j,d in enumerate(ds) if NAMES[k]==d['name']],default=(0,None))
            if match[0]>=.5:tp+=1;ds.pop(match[1])
        fp+=len(ds)
    results[case]=dict(n=n,yolo_tp=tp,yolo_fp=fp,yolo_fn=n-tp,yolo_recall=tp/n,mobile_correct=good,mobile_accuracy=good/n)
Path('results/stress.json').write_text(json.dumps(results,indent=2))
