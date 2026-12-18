# training/

Eğitim kartta yapılmak zorunda değildir.

- `v19/` — YOLO11n V19 paketi. Önerilen tek ağ `v19_best.pt` / `v19_best.onnx`. Ayrıntı `v19/OKU.md` içindedir.
- `dataset/` — sınıf kilidi ve oturum ayrımı iskeleti.
- Eski kare/daire betikleri `arsiv/kare-daire/training/` altındadır. V19 ürün modeli değildir.

Yeniden eğitim `training/v19` içinden, `ultralytics` kurulu ortamda `python egit.py` ile yapılır. Bu işlem `v19.pt` üzerine yazar. Ürün dosyasının yerel yolu `model/v19_best.onnx` olur. Ağırlıklar AGPL-3.0 koşulları karşılanmadığı için depoya konmaz. Eğitim görüntüleri video paylaşım izinleri doğrulanmadığı için bu pakette yoktur.
