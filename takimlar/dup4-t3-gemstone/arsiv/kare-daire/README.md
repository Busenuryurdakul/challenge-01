# Eski kare/daire denemesi

Bu klasör önceki şekil denemesinin kodunu tutar. V1.3 tesliminin parçası değildir.

- `src/cikarim.py` ve `src/goruntu.py` kare/daire sınıflandırıcısıdır.
- `training/sekil.py`, `training/egit.py` ve `training/test_seti_olustur.py` o denemenin eğitim betikleridir.
- `model/agirliklar.json` o denemenin ağırlığıdır.

Jüri `degerlendir.sh`, `model/v19_best.onnx` ve `test-seti/` bu klasörü okumaz. Kutu F1 `kutu-test-seti/` üzerindedir. Karar noktası Micro F1 ayrıdır.
