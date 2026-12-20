#!/usr/bin/env bash
# Kart üzerindeki tam O1 sırası. Bağlantı yokken çalıştırılmaz.
set -euo pipefail
KOK="$(cd "$(dirname "$0")" && pwd)"
cd "$KOK"
if [[ "$(uname -s)" != "Linux" ]]; then
  echo "Bu betik O1 Linux üzerinde çalışır." >&2
  exit 1
fi
if [[ "$(uname -m)" != "aarch64" ]]; then
  echo "Makine aarch64 değil: $(uname -m)" >&2
  exit 1
fi
if [[ -f /opt/t3-edgeai-env ]]; then
  # shellcheck disable=SC1091
  source /opt/t3-edgeai-env
else
  echo "/opt/t3-edgeai-env yok" >&2
  exit 1
fi
mkdir -p "$KOK/sonuclar"
python3 olcum/dogrula.py
python3 olcum/kart_kontrol.py
python3 olcum/test_cpu.py --kart-zorunlu --cikti "$KOK/sonuclar/cpu"
if [[ ! -d "$KOK/artifacts" ]]; then
  python3 olcum/tidl_derle.py --artifacts "$KOK/artifacts" --cikti "$KOK/sonuclar"
fi
python3 olcum/tidl_dogrula.py --artifacts "$KOK/artifacts" --cikti "$KOK/sonuclar"
python3 olcum/test_tidl.py --kart-zorunlu --artifacts "$KOK/artifacts" --cikti "$KOK/sonuclar/tidl"
python3 - <<'PY'
import csv, json
from pathlib import Path
kok = Path("sonuclar")
satirlar = []
for ad in ("cpu/cpu.json", "tidl/tidl.json"):
    yol = kok / ad
    if yol.is_file():
        govde = json.loads(yol.read_text(encoding="utf-8"))
        satirlar.append({
            "yol": govde.get("yol"),
            "ornek_sayisi": govde.get("ornek_sayisi"),
            "fps": govde.get("fps"),
            "gecikme_ort_ms": govde.get("gecikme_ort_ms"),
            "gecikme_p95_ms": govde.get("gecikme_p95_ms"),
            "ram_bayt": govde.get("ram_bayt"),
            "kutu_f1": govde.get("kutu_f1"),
            "tidl_aktif": govde.get("tidl_aktif"),
            "o1_olcumu": govde.get("o1_olcumu"),
        })
(kok / "ozet.json").write_text(json.dumps(satirlar, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
if satirlar:
    with (kok / "ozet.csv").open("w", encoding="utf-8", newline="") as tutamac:
        yazici = csv.DictWriter(tutamac, fieldnames=list(satirlar[0].keys()))
        yazici.writeheader()
        yazici.writerows(satirlar)
print(json.dumps(satirlar, ensure_ascii=False, indent=2))
PY
