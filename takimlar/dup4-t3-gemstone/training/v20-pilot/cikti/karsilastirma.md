# V20 pilot karşılaştırması

Sentetik görüntüler. Fiziksel montaj başarısı değildir. Resmî yarışma skoru değildir. V20 ürün modeli değildir.

Karşılaştırma aynı 22 test görüntüsünde, güven 0.5 ve IoU 0.50 ile yapıldı. Test görüntüleri eğitime ve erken durdurmaya girmedi.

V19'un 110 görüntüdeki önceki sonucu ayrı referanstır: P 0.579, R 0.183, F1 0.278, TP 66, FP 48, FN 294. Bu satır 22 test sonucuyla karşılaştırılmaz.

Precision, recall, F1, TP, FP ve FN güven eşiği 0.5 ile sayıldı. mAP50 ve mAP50-95, IoU eşiği sabitken güven taramasıyla hesaplandı. Eşik test setinde seçilmedi.

Eğitim 66 sentetik kare, doğrulama 22 sentetik kare, 30 epoch, ilk 10 katman donduruldu. Doğrulama kaybı 30. epoch'a kadar düştü; kayıp ayrışması görülmedi. Circlip eğitimde en az kutu olan sınıftır (30). Testte dört segman kutusu 0.5 eşiğinin altında kaldı.

V20 pilot ONNX: 10 420 402 bayt, giriş `1×3×320×320`, çıkış `1×9×2100`. Aynı 22 karede yerel CPU ortalama gecikme V19 11.3 ms, V20 11.9 ms. Bu ölçüm O1 veya TIDL sonucu değildir.

## v19 / 22 test

Genel P 0.500 R 0.167 F1 0.250 mAP50 0.354 mAP50-95 0.130 TP 12 FP 12 FN 60

- shaft: P 0.000 R 0.000 F1 0.000 mAP50 0.000 mAP50-95 0.000 TP 0 FP 0 FN 18
- bearing: P 0.500 R 0.500 F1 0.500 mAP50 0.804 mAP50-95 0.151 TP 8 FP 8 FN 8
- washer: P 0.000 R 0.000 F1 0.000 mAP50 0.132 mAP50-95 0.074 TP 0 FP 0 FN 12
- circlip: P 0.000 R 0.000 F1 0.000 mAP50 0.058 mAP50-95 0.024 TP 0 FP 4 FN 10
- cover: P 1.000 R 0.250 F1 0.400 mAP50 0.774 mAP50-95 0.401 TP 4 FP 0 FN 12

Confusion: satır gerçek sınıf, sütun tahmin. Son satır eşleşmeyen tahmindir. Son sütun bulunamayan gerçek kutudur. Eşleşme aynı sınıf ve IoU 0.50 ister.

| | shaft | bearing | washer | circlip | cover | yok |
| --- | --- | --- | --- | --- | --- | --- |
| shaft | 0 | 0 | 0 | 0 | 0 | 18 |
| bearing | 0 | 8 | 0 | 2 | 0 | 6 |
| washer | 0 | 0 | 0 | 2 | 0 | 10 |
| circlip | 0 | 0 | 0 | 0 | 0 | 10 |
| cover | 0 | 0 | 0 | 0 | 4 | 12 |
| yok | 0 | 8 | 0 | 0 | 0 | 0 |

## v20 / 22 test

Genel P 1.000 R 0.917 F1 0.957 mAP50 1.000 mAP50-95 0.866 TP 66 FP 0 FN 6

- shaft: P 1.000 R 1.000 F1 1.000 mAP50 1.000 mAP50-95 0.896 TP 18 FP 0 FN 0
- bearing: P 1.000 R 1.000 F1 1.000 mAP50 1.000 mAP50-95 0.948 TP 16 FP 0 FN 0
- washer: P 1.000 R 0.833 F1 0.909 mAP50 1.000 mAP50-95 0.876 TP 10 FP 0 FN 2
- circlip: P 1.000 R 0.600 F1 0.750 mAP50 1.000 mAP50-95 0.697 TP 6 FP 0 FN 4
- cover: P 1.000 R 1.000 F1 1.000 mAP50 1.000 mAP50-95 0.911 TP 16 FP 0 FN 0

Confusion: satır gerçek sınıf, sütun tahmin. Son satır eşleşmeyen tahmindir. Son sütun bulunamayan gerçek kutudur. Eşleşme aynı sınıf ve IoU 0.50 ister.

| | shaft | bearing | washer | circlip | cover | yok |
| --- | --- | --- | --- | --- | --- | --- |
| shaft | 18 | 0 | 0 | 0 | 0 | 0 |
| bearing | 0 | 16 | 0 | 0 | 0 | 0 |
| washer | 0 | 0 | 10 | 0 | 0 | 2 |
| circlip | 0 | 0 | 0 | 6 | 0 | 4 |
| cover | 0 | 0 | 0 | 0 | 16 | 0 |
| yok | 0 | 0 | 0 | 0 | 0 | 0 |

