from vision.verify_scale import verify
import pytest

cfg = dict(size=[320,320], calibration=dict(size=[320,320],mm_per_px=.1,validated=False))
rows = [dict(frame=str(i), size=[320,320], reference_mm=5, pixels=50+i*.1) for i in range(3)]


def test_valid():
    assert verify(cfg, rows, .03)["calibration"]["validated"]
    assert not cfg["calibration"]["validated"]


@pytest.mark.parametrize("change", [dict(pixels=55),dict(frame="0"),dict(size=[1,1]),dict(pixels=float("nan"))])
def test_invalid(change):
    with pytest.raises(ValueError):
        verify(cfg, rows[:2]+[dict(rows[2], **change)], .03)
