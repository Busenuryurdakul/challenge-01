# DUP4 • YOLO11n | V1.3 yerel deney raporu

Pilot ağırlıklarından 7 tur ek eğitim. 140 sentetik eğitim görüntüsü ve 280 türev, 20 doğrulama görüntüsü ve 40 türev. 320×320 giriş. En iyi doğrulama ağırlıkları ONNX opset 13 olarak aktarıldı. NMS model dışında. Ultralytics AGPL-3.0.

## Ölçüm kapsamı

İki test grubunda da aynı sentetik üretici kullanıldı. İkinci grup farklı tohumla üretildi. Aynı karelere farklı bozulmalar uygulandı. Eşik 0,50 ve IoU 0,50. Recall gerçek etiketlerden bulunanların oranı, FP yanlış tespit sayısıdır. Bunlar parça ölçümleridir. Takımın karar noktası Micro F1 değeri ve saha başarısı henüz ölçülmedi. 90° dönüş düzlemseldir. Örtme deneyi maske kullanır. Gerçek perspektif, parça çakışması ve metal yansıması ayrıca sınanmalı.

## Yerel CPU

40 yeni kare, 5 ısınma, disk okuma ve kamera hariç ONNX ve gözlem oluşturma. 62.8 FPS, ortalama 15.93 ms, P95 16.69 ms, süreç tepe belleği 119.2 MiB. 10 karede PyTorch ile ONNX arasındaki en büyük ham koordinat farkı 0.000793 piksel, skor farkı 0.0000036.

## İlk test • 40 kare

|Koşul|Pilot recall|Yeni recall|Pilot FP|Yeni FP|Yeni TP / toplam|
|---|---:|---:|---:|---:|---:|
|Temiz|100.0%|100.0%|0|0|176 / 176|
|Bulanık|34.7%|100.0%|2|2|176 / 176|
|Düşük ışık|100.0%|100.0%|1|0|176 / 176|
|Parlama|90.9%|97.2%|5|0|171 / 176|
|90°|100.0%|100.0%|0|0|176 / 176|
|Kısmi örtme|81.8%|100.0%|9|2|176 / 176|

|Yeni model|Temiz recall|Bulanık recall|Bulanık precision|Bulanık TP / FP / FN|
|---|---:|---:|---:|---:|
|shaft|100.0%|100.0%|100.0%|39 / 0 / 0|
|bearing|100.0%|100.0%|100.0%|33 / 0 / 0|
|washer|100.0%|100.0%|94.6%|35 / 2 / 0|
|circlip|100.0%|100.0%|100.0%|33 / 0 / 0|
|cover|100.0%|100.0%|100.0%|36 / 0 / 0|
|total|100.0%|100.0%|98.9%|176 / 2 / 0|

## Yeni test • 40 kare

|Koşul|Pilot recall|Yeni recall|Pilot FP|Yeni FP|Yeni TP / toplam|
|---|---:|---:|---:|---:|---:|
|Temiz|100.0%|100.0%|1|0|178 / 178|
|Bulanık|34.8%|100.0%|1|0|178 / 178|
|Düşük ışık|100.0%|100.0%|0|0|178 / 178|
|Parlama|93.3%|95.5%|2|0|170 / 178|
|90°|100.0%|100.0%|0|0|178 / 178|
|Kısmi örtme|79.8%|100.0%|10|1|178 / 178|

|Yeni model|Temiz recall|Bulanık recall|Bulanık precision|Bulanık TP / FP / FN|
|---|---:|---:|---:|---:|
|shaft|100.0%|100.0%|100.0%|37 / 0 / 0|
|bearing|100.0%|100.0%|100.0%|37 / 0 / 0|
|washer|100.0%|100.0%|100.0%|35 / 0 / 0|
|circlip|100.0%|100.0%|100.0%|34 / 0 / 0|
|cover|100.0%|100.0%|100.0%|35 / 0 / 0|
|total|100.0%|100.0%|100.0%|178 / 0 / 0|

## Decision Engine için

observations.jsonl dosyasında her satır bir V1.3 gözlemi. T04 ve görünürlük temsili. 40 kare hem görünür hem bilinmeyen durumla sınandı. Kalibrasyon yokken gap_mm boş kalır. retry.py ilk kare dahil üç deneme yapar. Bu sınır prototip tercihidir. Kanıt eksikse manuel incelemeye yönlendirir. Montaj onayı vermez. Dokuz senaryo kontrolü kayıtlar üzerinde çalıştırıldı. Gerçek kamera döngüsü ve ekip karar motoruyla uçtan uca test bekliyor.

## Tekrar çalıştırma

Temiz bir dizinde Python 3.13 sanal ortamıyla aşağıdaki sırayı kullanın. Eğitim adımı yeni ağırlık üretir. Paketteki modeli sınamak için train.py satırını atlayın.

```bash
python3.13 -m pip install -r requirements.txt
python3.13 prepare.py
python3.13 train.py
bash test.sh
```

known_kernel deneysel geri yüklemedir ve uygulamada kullanılmaz. O1 üzerinde standart pip ortamını kurmayın. TI çalışma ortamında derleme, hızlandırıcı kullanımı, çevrimdışı çıkarım ve süre ölçümü henüz doğrulanmadı. Gerçek etiketler, fiziksel ölçek kontrolü ve oturum bazlı saha testi gerekiyor.

## Gerçek veri geldiğinde

Oturumları ayırarak images ve labels altına train, val, test klasörlerini koyun. Sınıf sırası 0 shaft, 1 bearing, 2 washer, 3 circlip, 4 cover. Etiket satırları sınıf, normalize merkez x, merkez y, genişlik ve yükseklik içerir. Boş karede boş etiket dosyası gerekir. Aynı oturumu farklı gruplara bölmeyin. Denetleyici birebir kare tekrarlarını yakalar, benzer kareleri ve etiket doğruluğunu insan kontrol etmelidir.

```bash
export PYTHONPATH="$PWD/src:$PWD"
python3.13 real_train.py /veri/montaj
python3.13 real_train.py /veri/montaj --train
```

İkinci komut ayrı bir eğitim başlatır. Test grubunu model seçiminde kullanmayın.

## Ek doğrulama • 14 Aralık 2026

Bu bölüm yerel pakete aittir. Tüm örnekler sentetiktir. Sınıf bazlı kesinlik, duyarlılık ve F1 değerleri results/class_scores.csv dosyasındadır. Yansıma testinde pul sınıfının duyarlılığı %80, F1 değeri %88,89 oldu. Gerçek veri toplarken yansımalı pul örneklerine öncelik verilmeli.

40 karelik video denemesinde A modunda eksik parça içeren 17 karenin tamamı doğrulanamadı, 23 kare geçerli sayıldı. D modunda ölçek bulunmadığından 40 kare de doğrulanamadı. Bu denemede yanlış onay görülmemesi sahadaki hata oranını göstermez. Geçerli gözlem, nihai montaj onayı anlamına gelmez.

İdeal şeritlerde 123 ölçümün ortalama mutlak hatası 0,0167 mm, en büyük hata 0,05 mm oldu. Beş geçersiz kontrol reddedildi. Gerçek kamera kalibrasyonu, bulanıklık eşiğinin sahada ayarlanması, gerçek görüntülerle GPU eğitimi ve O1/TIDL testi bekliyor.
