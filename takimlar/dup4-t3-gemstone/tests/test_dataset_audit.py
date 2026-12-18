"""Veri kaynağı, gönderme güveni ve yakın tekrar denetimi için küçük test."""
import csv
import hashlib
import sys
import tempfile
from pathlib import Path

from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "training" / "dataset"))
from audit_images import audit


def write_manifest(root, rows):
    path = root / "manifest.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return path


def test_cross_split_leakage():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        Image.new("RGB", (32,32), "green").save(root/"a.png")
        (root/"b.png").write_bytes((root/"a.png").read_bytes())
        (root/"a.txt").write_text("1 0.5 0.5 0.2 0.2\n")
        (root/"b.txt").write_text("1 0.5 0.5 0.2 0.2\n")
        rows = [dict(path=f"{name}.png",session="s1",source_record="episode-1",license="verified",sha256=hashlib.sha256((root/f"{name}.png").read_bytes()).hexdigest(),split=split,label_path=f"{name}.txt",label_reviewed="true",usage="approved_yolo",scenario="normal",lighting="normal",view="front") for name,split in [("a","train"),("b","test")]]
        report = audit(root, write_manifest(root,rows))
        codes={e["issue"] for e in report["errors"]}
        assert {"SESSION_LEAKAGE","SOURCE_LEAKAGE","FILE_HASH_DUPLICATE","PIXEL_HASH_DUPLICATE"} <= codes
        assert report["similarity"]["cross_split_pairs"]==1
        assert report["class_boxes"]["train"]["bearing"]==1
        assert not report["ready_for_human_review"]
        assert not report["official_evaluation_ready"]


def test_unreviewed_reference():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        Image.new("RGB",(32,32),"white").save(root/"r.png")
        row=dict(path="r.png",session="r1",source_record="external-episode",license="reference",sha256=hashlib.sha256((root/"r.png").read_bytes()).hexdigest(),split="",label_path="",label_reviewed="",usage="external_reference_only",scenario="",lighting="",view="")
        report=audit(root,write_manifest(root,[row]))
        assert report["images"]==report["sha256_verified"]==report["external_reference_rows"]==1
        assert not report["ready_for_human_review"]
        assert report["diversity"]["lighting"]=={"UNSPECIFIED":1}
        row.update(split="train",sha256="incorrect")
        report=audit(root,write_manifest(root,[row]))
        assert {"REFERENCE_IN_SPLIT","HASH_MISSING_OR_MISMATCH"} <= {e["issue"] for e in report["errors"]}


if __name__=="__main__":
    test_cross_split_leakage()
    test_unreviewed_reference()
    print("2 veri denetimi test grubu geçti (temsilî veri).")
