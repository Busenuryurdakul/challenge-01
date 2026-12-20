#!/usr/bin/env bash
set -uo pipefail
CIKTI="$HOME/o1-deneme-2026-12-20/devam"
mkdir -p "$CIKTI" "$HOME/v21-aday"
source /opt/t3-edgeai-env
export PYTHONPATH="$HOME/dup4/src:$HOME/.local/lib/python3.10/site-packages:${PYTHONPATH:-}"

{
  echo "hostname=$(hostname)"
  echo "date=$(date -Iseconds)"
  echo "--- unshare ---"
  if unshare -n true; then echo unshare_n_ok; else echo unshare_n_fail; fi
  if unshare --user --map-root-user --net true; then echo unshare_user_net_ok; else echo unshare_user_net_fail; fi
  if sudo -n unshare -n true; then echo sudo_unshare_n_ok; else echo sudo_unshare_n_fail; fi
  echo "--- firmware ---"
  dpkg -l t3-edgeai-firmware arm-tidl-j722s t3-onnxruntime t3-gem-o1-edgeai
  echo "--- tidl import bins ---"
  find /usr /opt "$HOME" -iname '*tidl_model_import*' 2>/dev/null || true
  echo "TIDL_TOOLS_PATH=${TIDL_TOOLS_PATH-}"
  echo "EDGEAI_SDK_VERSION=${EDGEAI_SDK_VERSION-}"
  echo "SOC=${SOC-}"
  ls /opt/tidl_tools 2>/dev/null || echo tidl_tools_yok
  command -v tidl_model_import || echo tidl_model_import_yok
} > "$CIKTI/tidl_ortam.txt"

python3 "$HOME/o1_devam_test_20.py"

if [ -f "$HOME/v21-aday/v21_best.onnx" ]; then
  python3 "$HOME/o1-aktarim/olcum/test_cpu.py" \
    --model "$HOME/v21-aday/v21_best.onnx" \
    --test-seti "$HOME/o1-aktarim/test-seti" \
    --cikti "$CIKTI/v21_cpu" \
    --esik 0.5 \
    --kart-zorunlu
fi

python3 - <<'PY' > "$CIKTI/cevrimdisi_host.json"
import json, socket
host = {"ssh_host": True}
try:
    s = socket.create_connection(("1.1.1.1", 53), 2)
    s.close()
    host["dis_baglanti"] = True
except Exception as exc:
    host["dis_baglanti"] = False
    host["dis_hata"] = str(exc)
print(json.dumps(host))
PY

YONTEM=""
if unshare -n true 2>/dev/null; then
  YONTEM="n"
elif unshare --user --map-root-user --net true 2>/dev/null; then
  YONTEM="user"
elif sudo -n unshare -n true 2>/dev/null; then
  YONTEM="sudo"
fi

if [ -z "$YONTEM" ]; then
  python3 - <<'PY'
import json
from pathlib import Path
Path.home().joinpath("o1-deneme-2026-12-20/devam/cevrimdisi.json").write_text(json.dumps({
    "durum": "NOT_TESTED",
    "neden": "izole_ag_alani_acilamadi",
    "ssh_kesilmedi": True,
}, indent=2) + "\n", encoding="utf-8")
print("cevrimdisi NOT_TESTED")
PY
else
  set +e
  if [ "$YONTEM" = "n" ]; then
    unshare -n -- python3 "$HOME/o1_cevrimdisi_ic_20.py"
  elif [ "$YONTEM" = "user" ]; then
    unshare --user --map-root-user --net -- python3 "$HOME/o1_cevrimdisi_ic_20.py"
  else
    sudo -n unshare -n -- python3 "$HOME/o1_cevrimdisi_ic_20.py"
  fi
  KOD=$?
  set -e
  if [ ! -f "$CIKTI/cevrimdisi.json" ]; then
    python3 - <<PY
import json
from pathlib import Path
Path.home().joinpath("o1-deneme-2026-12-20/devam/cevrimdisi.json").write_text(json.dumps({
    "durum": "NOT_TESTED",
    "neden": "izole_calisma_basarisiz",
    "cikis": $KOD,
    "yontem": "$YONTEM",
    "ssh_kesilmedi": True,
}, indent=2) + "\n", encoding="utf-8")
print("cevrimdisi NOT_TESTED")
PY
  else
    python3 - <<PY
import json
from pathlib import Path
yol = Path.home() / "o1-deneme-2026-12-20/devam/cevrimdisi.json"
veri = json.loads(yol.read_text(encoding="utf-8"))
veri["yontem"] = "$YONTEM"
yol.write_text(json.dumps(veri, indent=2) + "\n", encoding="utf-8")
PY
  fi
fi

python3 - <<'PY' > "$CIKTI/cevrimdisi_host_sonra.json"
import json, socket
host = {"ssh_host_sonra": True}
try:
    s = socket.create_connection(("1.1.1.1", 53), 2)
    s.close()
    host["dis_baglanti"] = True
except Exception as exc:
    host["dis_baglanti"] = False
    host["dis_hata"] = str(exc)
print(json.dumps(host))
PY

sha256sum "$HOME/dup4/model/v19_best.onnx" | tee "$CIKTI/v19_sha256_son.txt"
echo "devam bitti"
