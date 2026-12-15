import pytest
from field import audit,label
from pathlib import Path
import cv2,numpy as np
def dataset(root):
    for i,s in enumerate(('train','val','test')):
        for d in ('images','labels'):(root/d/s).mkdir(parents=True)
        cv2.imwrite(str(root/'images'/s/(s+'__01.png')),np.full((20,20,3),i,np.uint8))
        (root/'labels'/s/(s+'__01.txt')).write_text('\n'.join(label((3*c,2,2,3),20,20,c) for c in range(5)))
def test_boxes(tmp_path):
    dataset(tmp_path)
    assert audit(tmp_path)['boxes']['train']==[1]*5
def test_leak(tmp_path):
    dataset(tmp_path)
    for p in tmp_path.glob('*/val/val__01.*'):p.rename(p.with_name('train__01'+p.suffix))
    with pytest.raises(ValueError,match='Oturum'):audit(tmp_path)
def test_copy(tmp_path):
    dataset(tmp_path)
    (tmp_path/'images/test/test__01.png').write_bytes((tmp_path/'images/train/train__01.png').read_bytes())
    with pytest.raises(ValueError,match='Tekrarlı'):audit(tmp_path)
def test_bounds():
    with pytest.raises(ValueError):label((8,8,3,2),10,10,1)
def test_missing(tmp_path):
    dataset(tmp_path)
    (tmp_path/'labels/val/val__01.txt').unlink()
    with pytest.raises(FileNotFoundError):audit(tmp_path)
