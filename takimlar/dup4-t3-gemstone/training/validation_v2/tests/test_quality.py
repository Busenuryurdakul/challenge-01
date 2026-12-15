import cv2,json,pytest
from vision.quality import remeasure
from vision.bridge import OnnxGozlem

@pytest.fixture
def sample():
    cfg=json.load(open('configs/vision.json'))
    b=OnnxGozlem('model/robust.onnx',cfg)
    im=cv2.imread('sample.jpg')
    return b,im,dict.fromkeys(cfg['slots'],'VISIBLE')

def test_focus(sample):
    b,im,v=sample
    blurred=cv2.GaussianBlur(im,(15,15),4)
    state,h=remeasure(b,[(1,1,blurred,v),(2,2,im,v)],sid='sim',point='T04',required=['shaft_1'],min_focus=20)
    assert state=='READY_FOR_DECISION' and len(h)==2
    assert all(p['visibility']=='UNKNOWN' for p in h[0]['observation']['parts'])
    assert h[1]['observation']['event_type']=='RECHECK'

def test_no_scale(sample):
    b,im,v=sample
    state,h=remeasure(b,[(i,i,im,v) for i in range(5)],sid='sim',point='T04',required=['bearing_1'],min_focus=20,need_gap=True)
    assert state=='MANUAL_REVIEW' and len(h)==3

def test_stale(sample):
    b,im,v=sample
    with pytest.raises(ValueError,match='stale'):
        remeasure(b,[(1,2,im,{}),(1,3,im,v)],sid='sim',point='T04',required=['washer_1'],min_focus=20)
