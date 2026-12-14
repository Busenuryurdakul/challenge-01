import json
from pathlib import Path
from evaluation.runner import calistir


def test_unscored_shapes(tmp_path):
    shapes = Path(__file__).parent / "fixtures" / "legacy"
    for name in ("kare", "daire"):
        assert (shapes / "goruntuler" / name / "sample.pgm").is_file()
    assert calistir(shapes, tmp_path, tmp_path / "no_model") == 1
    report = json.loads((tmp_path / "sonuc.durum.json").read_text())
    assert report["neden"] == "kare_daire_seti"
    assert not report["resmi_sonuc"]
    assert not (tmp_path / "sonuc.json").exists()
