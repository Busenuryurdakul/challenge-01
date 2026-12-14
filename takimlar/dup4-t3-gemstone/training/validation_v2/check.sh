set -eu
export PYTHONPATH="$PWD/src:$PWD:${PYTHONPATH:-}"
mkdir -p results
python3 -m pytest -q tests > results/tests.txt
python3 retry.py >results/retry.txt
python3 board_check.py >results/device.json
python3 -m algorithms.yolo_integration --image sample.jpg --visible S1 B1 W1 C1 K1 --required shaft_1 bearing_1 washer_1 circlip_1 >results/onnx.json
python3 -m algorithms.yolo_integration --jsonl observations.jsonl --independent --required shaft_1 bearing_1 washer_1 circlip_1 >results/ab.jsonl
python3 - <<'PY'
import json
rows=list(map(json.loads,open('results/ab.jsonl')))
assert len(rows)==40
for r in rows:
 d=r['decisions']
 assert set(d)==set('ABCD')
 assert d['C']['error_codes']==d['D']['error_codes']
print('40 x 4 OK')
PY
cat results/tests.txt results/retry.txt
