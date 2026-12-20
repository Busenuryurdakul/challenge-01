# V21 karşılaştırması

Bu ölçüm sentetik ve eski kutu görüntüler üzerindedir. Fiziksel montaj veya resmi yarışma skoru değildir. V21 ürün modeli değildir.

P, R, F1 ve TP/FP/FN değerleri ONNX `vision.runtime.detect` ile conf 0.5 ve IoU 0.50 noktasındadır. mAP50 ve mAP50-95 güven taramasıdır (conf 0.001).

Üç test kümesi hiperparametre, eşik ve kontrol noktası seçiminde kullanılmadı. Seçilen ağırlık `epoch19.pt` oldu. Seçim ölçütü, yeni val ve ornek110 val kümelerinde mil, pul ve segman F1 ortalamasıdır.

## Eğitim kümesi

Eski V19 eğitimindeki 2016 video veya video türevi kare ve 172 video doğrulama karesi paylaşım izni doğrulanmadığı için dışarıda bırakıldı. Lisansı yazılı olmayan 7 durağan kare de alınmadı. İzinli eski kaynak, üç Wikimedia fotoğrafıdır.

Eğitim satırı 1448: 600 kümesinin 408 train karesi, pul veya segman içeren karelerin bir ek kopyası, ornek110 train 66 karenin 6 tekrarı ve aynı pul/segman ek kopyası, üç Wikimedia karenin 6 tekrarı. Test özeti çakışması 0.

600 train: altı aile 68'er kare, T01–T04 102'şer kare, sekiz kamera 48–60 kare. Kutu: mil 408, rulman 408, pul 272, segman 340, kapak 372.

ornek110 train: A01–A05 ve kusur aşamaları 6'şar kare. Kamera: ön 24, çapraz 24, üst 9, yakın 9.

Başlangıç, `model/v19_best.pt` kopyasıdır. 20 epoch, freeze 10, AdamW lr0 0.00005, imgsz 320, beş sınıf. 20 epoch tamamlandı.

## Eski 301 kutu

| Model | P | R | F1 | mAP50 | mAP50-95 | TP | FP | FN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| V19 | 0.998 | 0.998 | 0.998 | 0.998 | 0.913 | 1295 | 3 | 2 |
| V20 | 0.451 | 0.411 | 0.430 | 0.447 | 0.369 | 533 | 649 | 764 |
| V21 | 0.680 | 0.749 | 0.713 | 0.772 | 0.700 | 971 | 457 | 326 |

Sınıf F1, conf 0.5:

| Sınıf | V19 | V20 | V21 |
| --- | ---: | ---: | ---: |
| mil | 0.998 | 0.121 | 0.371 |
| rulman | 0.992 | 0.966 | 0.992 |
| pul | 1.000 | 0.000 | 0.887 |
| segman | 1.000 | 0.030 | 0.674 |
| kapak | 1.000 | 0.446 | 0.603 |

V21 mil: P 0.598 R 0.269 TP 70 FP 47 FN 190. Pul: P 0.819 R 0.968 TP 240 FP 53 FN 8. Segman: P 0.851 R 0.558 TP 148 FP 26 FN 117. Kapak FP 331.

## 22 görüntülük montaj seti

Bu 22 kare eğitimde yoktur. Aynı ornek110 ailesinin train kareleri V21 eğitimine girdi.

| Model | P | R | F1 | mAP50 | mAP50-95 | TP | FP | FN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| V19 | 0.500 | 0.167 | 0.250 | 0.354 | 0.130 | 12 | 12 | 60 |
| V20 | 0.963 | 0.361 | 0.525 | 0.462 | 0.236 | 26 | 1 | 46 |
| V21 | 1.000 | 0.972 | 0.986 | 0.976 | 0.872 | 70 | 0 | 2 |

Sınıf F1: V21 mil 1.000, rulman 1.000, pul 1.000, segman 0.889, kapak 1.000. Segman TP 8 FN 2.

## 120 görüntülük yeni montaj seti

| Model | P | R | F1 | mAP50 | mAP50-95 | TP | FP | FN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| V19 | 0.022 | 0.006 | 0.009 | 0.032 | 0.012 | 3 | 135 | 527 |
| V20 | 0.975 | 0.966 | 0.971 | 0.979 | 0.832 | 512 | 13 | 18 |
| V21 | 0.980 | 0.828 | 0.898 | 0.890 | 0.653 | 439 | 9 | 91 |

Sınıf F1, conf 0.5:

| Sınıf | V19 | V20 | V21 |
| --- | ---: | ---: | ---: |
| mil | 0.023 | 1.000 | 0.949 |
| rulman | 0.000 | 1.000 | 0.996 |
| pul | 0.000 | 0.988 | 0.566 |
| segman | 0.011 | 0.969 | 0.895 |
| kapak | 0.000 | 0.895 | 0.910 |

V21 pul: P 0.970 R 0.400 TP 32 FP 1 FN 48. mAP50 pul 0.654, mAP50-95 pul 0.366.

## Ayrı tutulan ornek55

55 kare eğitim, doğrulama, eşik ve kontrol noktası seçiminde yoktur. Üç resmi test kümesinden ayrıdır.

| Model | P | R | F1 | mAP50 | mAP50-95 | TP | FP | FN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| V19 | 0.329 | 0.124 | 0.180 | 0.121 | 0.049 | 23 | 47 | 163 |
| V20 | 0.750 | 0.242 | 0.366 | 0.339 | 0.170 | 45 | 15 | 141 |
| V21 | 0.763 | 0.242 | 0.367 | 0.319 | 0.132 | 45 | 14 | 141 |

V21 pul recall 0. Segman recall 0.040.

## ONNX, CPU ve zincir

V21 ONNX 10420402 bayt, SHA-256 `b7e9901313a286e540539eb8ac3c16bbdcb5f52245c40d3f5cf38cb034d527ca`. Giriş 1×3×320×320, çıkış 1×9×2100. PyTorch ve ONNX, kutu / 640 montaj / ornek110 karelerinde aynı sınıf ve kutu sayısını verdi.

Yerel CPU, 120 yeni montaj karesi, `vision.runtime.detect`: V19 12.69 ms ortalama, p95 15.04; V20 13.39 / 14.56; V21 13.20 / 14.23. Bu süre O1 veya TIDL ölçümü değildir.

Ürün `configs/vision.json` değişmedi: size 320, min_conf 0.5, calibration null. 640 kaynak karede V21 beş Observation kutusu üretti, görünürlük UNKNOWN, gap_mm null, reçete UNVERIFIED, production_plan_allowed false. 320 kutu karesinde V21 bir pul kutusu ve üç kapak kutusu üretti; kapak yuvasındaki çoklu aday UNKNOWN ve boş bbox oldu.

V19 ve V20 ağırlık özetleri eğitim öncesi değerlerde kaldı. V21 `model/` klasörüne kopyalanmadı.
