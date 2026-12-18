"""Görüntü kanıtı tanısı; V1.3 Observation alanlarını değiştirmez."""
import math


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def valid_roi(roi, size):
    return (isinstance(roi, (list, tuple)) and len(roi) == 4
            and all(type(v) is int for v in roi)
            and 0 <= roi[0] < roi[2] <= size[0]
            and 0 <= roi[1] < roi[3] <= size[1])


def in_roi(detection, roi):
    center = detection.get("center")
    return (isinstance(center, (list, tuple)) and len(center) == 2
            and all(number(v) for v in center)
            and roi[0] <= center[0] < roi[2]
            and roi[1] <= center[1] < roi[3])


def valid_detection(detection, size):
    box = detection.get("bbox")
    score = detection.get("confidence")
    return (isinstance(box, (list, tuple)) and len(box) == 4
            and all(number(v) for v in box)
            and 0 <= box[0] < box[2] <= size[0]
            and 0 <= box[1] < box[3] <= size[1]
            and number(score) and 0 <= score <= 1
            and in_roi(detection, box))


def assess_slot(detections, slot, size, min_conf, visibility="UNKNOWN"):
    """Operatorün görünürlük kanıtını tespit güveninden ayrı tutar."""
    if visibility not in ("VISIBLE", "OCCLUDED", "UNKNOWN"):
        raise ValueError("visibility")
    if not number(min_conf) or not 0 < min_conf <= 1:
        raise ValueError("min_conf")
    if not valid_roi(slot.get("roi"), size):
        return None, "UNKNOWN", "INVALID_ROI"
    same = [d for d in detections if d.get("name") == slot["name"]]
    if any(not valid_detection(d, size) for d in same):
        return None, "UNKNOWN", "INVALID_DETECTION"
    inside = [d for d in same if in_roi(d, slot["roi"])]
    if len(inside) > 1:
        return None, "UNKNOWN", "MULTIPLE_CANDIDATES"
    if not inside and same:
        return None, "UNKNOWN", "OUTSIDE_ROI"
    candidate = inside[0] if inside else None
    if candidate and candidate["confidence"] < min_conf:
        return candidate, "UNKNOWN", "LOW_CONFIDENCE"
    if visibility != "VISIBLE":
        return candidate, visibility, "OCCLUDED" if visibility == "OCCLUDED" else "VISIBILITY_UNCONFIRMED"
    if candidate is None:
        return None, "VISIBLE", "NO_CANDIDATE_IN_VISIBLE_ROI"
    return candidate, "VISIBLE", "DETECTED"


def calibrated_strip(cal, size):
    if not isinstance(cal, dict) or cal.get("validated") is not True or cal.get("size") != list(size):
        return None
    strip, scale = cal.get("strip"), cal.get("mm_per_px")
    if not valid_roi(strip, size) or not number(scale) or scale <= 0:
        return None
    return strip, scale


def bearing_retry_roi(detections, cfg, visible, size):
    """İkinci geçiş yalnız açıkça görünür, özel B1 ROI ve aday yoksa denenir."""
    slot = cfg.get("slots", {}).get("B1")
    if not slot or slot.get("name") != "bearing" or (visible or {}).get("B1") != "VISIBLE":
        return None
    roi = slot.get("roi")
    if not valid_roi(roi, size) or list(roi) == [0, 0, *size]:
        return None
    candidate, _, reason = assess_slot(detections, slot, size, cfg["min_conf"], "VISIBLE")
    if candidate is None and reason == "NO_CANDIDATE_IN_VISIBLE_ROI":
        return roi
    return None


def shift_detection(detection, x, y):
    """Kırpım kutusunu orijinal görüntü koordinatına taşır."""
    l, t, r, b = detection["bbox"]
    cx, cy = detection["center"]
    return dict(detection, bbox=[l+x, t+y, r+x, b+y], center=[cx+x, cy+y], origin="bearing_roi_retry")
