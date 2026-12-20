import glob
import sys
import time
from pathlib import Path

import cv2

KOK = Path.home() / "o1-aktarim"
sys.path.insert(0, str(KOK / "src"))
from vision.runtime import detect, session  # noqa: E402

s = session(str(KOK / "model" / "v19_best.onnx"))
f = sorted(glob.glob(str(KOK / "test-seti" / "goruntuler" / "*")))[0]
t = time.time()
r = detect(s, cv2.imread(f), 0.5)
print(Path(f).name, len(r), [d["name"] for d in r], round(time.time() - t, 3), s.get_providers())
