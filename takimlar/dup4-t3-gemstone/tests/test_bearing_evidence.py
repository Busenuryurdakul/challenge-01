"""Rulman kanıtını model/kamera gerektirmeden denetler."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vision.evidence import assess_slot, calibrated_strip, bearing_retry_roi, shift_detection
from vision.adapter import uyarla

SIZE = [320, 320]
SLOT = {"name": "bearing", "roi": [60, 50, 220, 220]}
D = {"name": "bearing", "bbox": [80, 80, 120, 120], "center": [100, 100], "confidence": .9}


def test_visibility_and_confidence():
    assert assess_slot([D], SLOT, SIZE, .5)[1:] == ("UNKNOWN", "VISIBILITY_UNCONFIRMED")
    assert assess_slot([D], SLOT, SIZE, .5, "OCCLUDED")[1:] == ("OCCLUDED", "OCCLUDED")
    assert assess_slot([D], SLOT, SIZE, .5, "VISIBLE")[1:] == ("VISIBLE", "DETECTED")
    assert assess_slot([dict(D, confidence=.4)], SLOT, SIZE, .5, "VISIBLE")[1:] == ("UNKNOWN", "LOW_CONFIDENCE")
    assert assess_slot([D, D], SLOT, SIZE, .5, "VISIBLE")[1:] == ("UNKNOWN", "MULTIPLE_CANDIDATES")


def test_missing_and_outside():
    assert assess_slot([], SLOT, SIZE, .5, "VISIBLE") == (None, "VISIBLE", "NO_CANDIDATE_IN_VISIBLE_ROI")
    outside = dict(D, bbox=[10,10,30,30], center=[20,20])
    assert assess_slot([outside], SLOT, SIZE, .5, "VISIBLE") == (None, "UNKNOWN", "OUTSIDE_ROI")
    assert assess_slot([dict(D, confidence=float("nan"))], SLOT, SIZE, .5, "VISIBLE")[1:] == ("UNKNOWN", "INVALID_DETECTION")
    assert assess_slot([D], dict(SLOT, roi=[0,0,400,400]), SIZE, .5, "VISIBLE")[1:] == ("UNKNOWN", "INVALID_ROI")


def test_scale_and_retry():
    cal = {"validated":True, "size":SIZE, "strip":[0,0,30,30], "mm_per_px":.05}
    assert calibrated_strip(cal,SIZE) == ([0,0,30,30],.05)
    for invalid in [None, {}, dict(cal,validated=False), dict(cal,mm_per_px=float("inf")),dict(cal,size=[100,100]),dict(cal,strip=[0,0,999,999])]:
        assert calibrated_strip(invalid,SIZE) is None
    cfg = {"slots":{"B1":SLOT},"min_conf":.5}
    assert bearing_retry_roi([], cfg, {"B1":"VISIBLE"}, SIZE)==SLOT["roi"]
    assert bearing_retry_roi([], cfg, None, SIZE) is None
    assert bearing_retry_roi([D], cfg, {"B1":"VISIBLE"}, SIZE) is None
    assert bearing_retry_roi([], dict(cfg,slots={"B1":dict(SLOT,roi=[0,0,*SIZE])}),{"B1":"VISIBLE"},SIZE) is None
    assert shift_detection(D,10,20)["bbox"] == [90,100,130,140]


def test_adapter_visible_empty_and_unknown():
    row = {"part_id":"B1","session_id":"dev","frame_id":1,"timestamp_ms":10,
           "event_type":"OBSERVE","bbox":None,"confidence":None,"visibility":"VISIBLE",
           "gap_mm":None,"evidence_id":"dev-1-B1"}
    def observe(item):
        return uyarla([item],decision_point_id="T01",source="representative",
                      image={"width":320,"height":320})["parts"][1]
    part=observe(row)
    assert part["visibility"]=="VISIBLE" and part["bbox"] is None and part["confidence"] is None
    assert part["evidence_id"]=="dev-1-B1"
    assert observe(dict(row,confidence=.9))["visibility"]=="UNKNOWN"
    assert observe(dict(row,visibility="OCCLUDED"))["visibility"]=="OCCLUDED"
    assert observe(dict(row,visibility="UNKNOWN"))["visibility"]=="UNKNOWN"
    detected=observe(dict(row,bbox=D["bbox"],confidence=.9,gap_mm=1.0))
    assert detected["bbox"]==[80,80,40,40] and detected["gap_mm"] is None


if __name__ == "__main__":
    test_visibility_and_confidence()
    test_missing_and_outside()
    test_scale_and_retry()
    test_adapter_visible_empty_and_unknown()
    print("4 rulman kanıtı test grubu geçti (temsilî veri).")
