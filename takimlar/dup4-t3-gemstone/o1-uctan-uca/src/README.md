# src/

Kart üzerinde çalışan çıkarım kodu. Kurulum bittikten sonra internet bağlantısı gerekmez.

- `vision/runtime.py` — V19 ONNX oturumu, 320×320 ön işleme ve kutu tespiti.
- `uygulama.py` — tek görüntüde tespit listesi yazar.
- `degerlendir.py` — `kutu-test-seti/` üzerinde kutu F1 hesaplar. Bu sayı karar noktası Micro F1 değildir.
- `evaluation/` — karar noktası Micro F1. Bağımsız sıralı oturum yokken resmî `sonuc.json` yazmaz.
- `vision/v19_gozlem.py` — V19 kutusunu Observation satırına bağlar. Görünürlük yoksa parça UNKNOWN kalır.
