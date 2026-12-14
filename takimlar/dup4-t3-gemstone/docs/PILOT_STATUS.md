# DUP4 | Görüntü pilotu ve entegrasyon durumu

40 sentetik test karesinde 176 etiketli parça. Güven ve IoU eşikleri 0,50. Hücrelerde doğru tespit / gerçek kutu sayısı var. Son sütun yanlış pozitif sayısıdır.

| Koşul | Mil | Rulman | Pul | Segman | Kapak | Recall | FP |
|---|---|---|---|---|---|---|---|
| Temiz | 39/39 | 33/33 | 35/35 | 33/33 | 36/36 | %100,00 | 0 |
| Gauss bulanıklığı | 2/39 | 22/33 | 0/35 | 1/33 | 36/36 | %34,66 | 2 |
| Bulanıklık giderme deneyi | 13/39 | 28/33 | 0/35 | 0/33 | 35/36 | %43,18 | 42 |
| Parlaklık %45 | 39/39 | 33/33 | 35/35 | 33/33 | 36/36 | %100,00 | 1 |
| Yapay parlama | 33/39 | 32/33 | 35/35 | 29/33 | 31/36 | %90,91 | 5 |
| Düzlemde 90° dönüş | 39/39 | 33/33 | 35/35 | 33/33 | 36/36 | %100,00 | 0 |
| Kutunun %35’ini kapatma | 38/39 | 18/33 | 26/35 | 26/33 | 36/36 | %81,82 | 9 |

Bulanıklık giderme deneyinde bozulmanın çekirdeği önceden biliniyordu. Yanlış pozitifler 2’den 42’ye çıktı. Filtreyi ana akışa eklemedik. Model yeniden eğitilmedi. Düzlemde dönüş farklı kamera perspektiflerini, yapay parlama gerçek metal yansımasını doğrulamaz.

Önceki yerel CPU pilotu 10 sentetik video karesinde 50,90 FPS, P95 22,91 ms ve 124,02 MiB işlem tepe belleği ölçtü. Model yükleme süresi hariçtir. Bu ölçüm ek filtreyi içermez. O1 ve TIDL sonuçları bekleniyor.

Kalibrasyon ve ölçek kontrol araçları hazır. Düşük güven UNKNOWN olarak iletilir. RECHECK olayı desteklenir. Kameradan otomatik yeniden çekim ve karar motorunun son doğrulaması denenmedi. Ekipten aynı düzenek için farklı ışık, kamera açısı, yansıma, odak ve örtülme örnekleri ile ölçüsü bilinen referans kareler gerekiyor.

Pilot arşivi açıldıktan sonra takım klasöründen yeniden çalıştırma komutu

    PYTHONPATH=src python training/stress_extra.py /path/to/DUP4

Her koşul için sınıf bazlı TP, FP ve FN değerleri stress_extra.json dosyasındadır.
