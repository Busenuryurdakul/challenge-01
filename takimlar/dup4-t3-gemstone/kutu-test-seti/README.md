# kutu-test-seti/

V19 tespit test bölümüdür. 301 görüntü vardır. Her görüntünün `etiketler/` altında aynı gövdeli YOLO etiketi durur. Bu görüntüler yereldeki `training/v19/veri/images/test` dosyalarıyla aynıdır. Video paylaşım izinleri doğrulanmadı.

Sınıf sırası `siniflar.txt` içindedir: `shaft`, `bearing`, `washer`, `circlip`, `cover`.

Bu set kutu F1 ölçümü içindir. Komut:

```bash
py -3 src/degerlendir.py --test-seti kutu-test-seti --model model/v19_best.onnx --sonuc kutu-sonuc.json
```

Karar noktası Micro F1 bu klasörden hesaplanmaz. Sıralı montaj oturumu `test-seti/` altındadır ve henüz fiziksel veri içermez. Eğitim görüntüleri `training/v19/veri/images/train` altındadır.
