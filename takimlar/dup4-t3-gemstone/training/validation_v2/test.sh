set -eu
export PYTHONPATH="$PWD/src:$PWD:${PYTHONPATH:-}"
python3 benchmark.py model/robust.onnx > metrics.json
python3 retry.py
python3 parity.py
python3 compare.py
