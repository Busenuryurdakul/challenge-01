"""301 kart tahmininden ilk 40 sirali goruntuyu ayirir. Kaynak dosyaya yazmaz."""

from __future__ import annotations

import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
TAHMIN = KOK / "o1-sonuclar" / "2026-12-18-1126" / "tam_301" / "kart_301_tahminler.json"
GORUNTU = KOK / "kutu-test-seti" / "goruntuler"
CIKTI = KOK / "o1-sonuclar" / "2026-12-18-1126" / "kart_ilk40"
CIKTI.mkdir(parents=True, exist_ok=True)
hedef = CIKTI / "kart_ilk40_tahminler.json"
if hedef.exists():
    raise SystemExit("cikti zaten var: " + str(hedef))

tum = json.loads(TAHMIN.read_text(encoding="utf-8"))
ilk40 = [p.name for p in sorted(y for y in GORUNTU.iterdir() if y.suffix.lower() in {".jpg", ".jpeg", ".png"})[:40]]
ayik = {ad: tum[ad] for ad in ilk40}
hedef.write_text(json.dumps(ayik, ensure_ascii=False) + "\n", encoding="utf-8")
(CIKTI / "kart_ilk40_liste.json").write_text(json.dumps(ilk40, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"adet": len(ayik), "ilk": ilk40[0], "son": ilk40[-1]}, ensure_ascii=False))
