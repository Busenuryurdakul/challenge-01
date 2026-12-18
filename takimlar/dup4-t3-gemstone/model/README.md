# model/

Ürün çıkarımının yerel dosyası `v19_best.onnx` olur. Eğitim ağırlığı `v19_best.pt` dosyasındadır. İkisi de Ultralytics YOLO11n ağırlığından türetilmiştir. YOLO11 ve bu türevler AGPL-3.0 kapsamındadır. Takım `LICENSE` dosyasındaki MIT metni bu koşulların yerine geçmez.

AGPL-3.0 dağıtım yükümlülükleri ve yarışmanın MIT lisans şartı birlikte kapatılmadığı için ağırlıklar bu depoya konmaz. `indir.txt` yazılmadı. HuggingFace veya Kaggle adresi yoktur. Dağıtım kuralı `docs/MODEL_DISTRIBUTION.md`, lisans okuması `docs/LICENSE_AND_DEPENDENCIES.md` içindedir. AGPL-3.0 metni `licenses/AGPL-3.0.txt` dosyasındadır.

Yerel kopyanın boyutu ve özeti 18 Aralık 2026'da yeniden ölçüldü:

| Dosya | Bayt | SHA256 |
| --- | --- | --- |
| `v19_best.onnx` | 10441808 | `a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d` |
| `v19_best.pt` | 5426586 | `54365719df9cd14a13e45b69814a0748f3272067207f0dfa3837712be6821013` |

Giriş `1×3×320×320`, çıkış `1×9×2100`. Sınıf sırası mil, rulman, pul, segman, kapaktır. Dosya yokken kenar kapısı `model_yok` verir. Çıkarım kodu model indirmez.
