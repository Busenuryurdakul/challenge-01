"""Çevrimdışı görüntü/kaynak denetimi; eğitim veya resmî skor üretmez.

Pillow eğitim ortamında kullanılır, kart gereksinimlerine eklenmez.
CSV alanları: path, session, source_record, license, sha256, split,
label_path, label_reviewed, usage, scenario, lighting, view.
"""
import argparse
import csv
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageOps
from validate_dataset import SINIFLAR, etiket_hatalari

SPLITS = {"train", "val", "test"}
APPROVED_USE = "approved_yolo"


def safe_path(root, value):
    if not value or Path(value).is_absolute():
        raise ValueError("relative path required")
    target = (root / value).resolve()
    if not target.is_relative_to(root):
        raise ValueError("path outside root")
    return target


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprints(path):
    sha = digest(path.read_bytes())
    with Image.open(path) as opened:
        im = ImageOps.exif_transpose(opened).convert("RGB")
        pixels = digest(str(im.size).encode("ascii") + im.tobytes())
        gray = im.convert("L").resize((9, 8))
        vals = list(gray.get_flattened_data() if hasattr(gray, "get_flattened_data") else gray.getdata())
        dhash = sum((vals[r*9+c] > vals[r*9+c+1]) << (r*8+c)
                    for r in range(8) for c in range(8))
    return sha, pixels, dhash


def audit(root, manifest, distance=4):
    root = Path(root).resolve()
    if not 0 <= distance <= 64:
        raise ValueError("dHash distance")
    with Path(manifest).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    errors, warnings = [], []
    files, exact, pixels = [], defaultdict(list), defaultdict(list)
    groups, origin_groups = defaultdict(set), defaultdict(set)
    counts = defaultdict(Counter)
    verified, references = 0, 0
    dimensions = {key: Counter() for key in ("scenario", "lighting", "view")}
    paths = set()
    for i, row in enumerate(rows, 2):
        rel = row.get("path", "")
        sid, split = row.get("session", ""), row.get("split", "")
        usage = row.get("usage", "")
        is_reference = usage == "external_reference_only"
        references += int(is_reference)
        issue = lambda what: errors.append({"line": i, "path": rel, "issue": what})
        if rel in paths:
            issue("DUPLICATE_PATH")
        paths.add(rel)
        if not sid or not row.get("source_record") or not row.get("license"):
            issue("MISSING_PROVENANCE")
        for field, counter in dimensions.items():
            counter[row.get(field) or "UNSPECIFIED"] += 1
        try:
            path = safe_path(root, rel)
            sh, ph, dh = fingerprints(path)
        except (OSError, ValueError, Image.DecompressionBombError):
            issue("INVALID_IMAGE")
            continue
        if not row.get("sha256") or sh != row.get("sha256", "").lower():
            issue("HASH_MISSING_OR_MISMATCH")
        else:
            verified += 1
        item = (rel, sid, split, dh)
        files.append(item)
        exact[sh].append(item)
        pixels[ph].append(item)
        if is_reference:
            if split in SPLITS:
                issue("REFERENCE_IN_SPLIT")
            continue
        if usage != APPROVED_USE:
            issue("USAGE_NOT_APPROVED")
        if split not in SPLITS:
            issue("SPLIT_MISSING_OR_INVALID")
        else:
            groups[sid].add(split)
            if row.get("source_record"):
                origin_groups[row["source_record"]].add(split)
        if str(row.get("label_reviewed", "")).lower() not in ("true", "1"):
            issue("LABEL_REVIEW_REQUIRED")
        try:
            label = safe_path(root, row.get("label_path"))
            label_text = label.read_text(encoding="utf-8")
            problems = etiket_hatalari(label_text)
            if problems:
                issue("INVALID_YOLO_LABEL")
            else:
                for line in label_text.splitlines():
                    if line.strip() and not line.lstrip().startswith("#"):
                        counts[split][SINIFLAR[int(line.split()[0])]] += 1
        except (OSError, ValueError):
            issue("LABEL_FILE_MISSING")
    for sid, splits in groups.items():
        if len(splits) > 1:
            errors.append({"issue": "SESSION_LEAKAGE", "session": sid, "splits": sorted(splits)})
    for origin, splits in origin_groups.items():
        if len(splits) > 1:
            errors.append({"issue": "SOURCE_LEAKAGE", "splits": sorted(splits)})
    for kind, found in (("FILE_HASH", exact), ("PIXEL_HASH", pixels)):
        for items in found.values():
            if len(items) > 1:
                existing = {a[2] for a in items if a[2] in SPLITS}
                record = {"issue": kind+"_DUPLICATE", "paths": [a[0] for a in items]}
                (errors if len(existing) > 1 else warnings).append(record)
    close_by_session = Counter()
    close_cross_split = []
    cross_count = 0
    between_sessions = 0
    for a, b in itertools.combinations(files, 2):
        if (a[3] ^ b[3]).bit_count() <= distance:
            if a[1] == b[1] and a[1]:
                close_by_session[a[1]] += 1
            elif a[1] and b[1]:
                between_sessions += 1
            if a[2] in SPLITS and b[2] in SPLITS and a[2] != b[2]:
                cross_count += 1
                if len(close_cross_split) < 50:
                    close_cross_split.append([a[0], b[0]])
    if cross_count:
        warnings.append({"issue": "SIMILAR_CROSS_SPLIT_REVIEW", "pairs": cross_count,
                         "examples": close_cross_split})
    split_counts = Counter(row.get("split") or "UNASSIGNED" for row in rows)
    no_bearing = [split for split in sorted(SPLITS) if not counts[split]["bearing"]]
    if no_bearing:
        warnings.append({"issue": "BEARING_LABELS_MISSING", "splits": no_bearing})
    if not rows or references or any(not split_counts[s] for s in SPLITS):
        warnings.append({"issue": "NOT_COMPLETE_APPROVED_TRAIN_VAL_TEST"})
    return {
        "role": "development_dataset_audit",
        "ready_for_human_review": bool(rows) and not errors and not cross_count and not no_bearing
                                  and not references and all(split_counts[s] for s in SPLITS),
        "official_evaluation_ready": False,
        "images": len(files), "sha256_verified": verified,
        "external_reference_rows": references,
        "sessions": len({x[1] for x in files if x[1]}),
        "unique_sha256": len(exact), "unique_decoded_pixels": len(pixels),
        "split_counts": dict(split_counts),
        "class_boxes": {s: dict(c) for s, c in counts.items()},
        "diversity": {k: dict(v) for k, v in dimensions.items()},
        "similarity": {"dhash_distance": distance, "within_session_pairs": dict(close_by_session),
                       "between_session_pairs": between_sessions, "cross_split_pairs": cross_count, "note": "Review candidates; not proof of duplicates."},
        "errors": errors, "warnings": warnings,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root")
    p.add_argument("manifest")
    p.add_argument("--out")
    p.add_argument("--distance", type=int, default=4)
    args = p.parse_args()
    result = audit(args.root, args.manifest, args.distance)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(text+"\n", encoding="utf-8")
    else:
        print(text)
    return 0 if result["ready_for_human_review"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
