# DUP4 • V2 ve V3 karşılaştırması

V2 robust.onnx ve V3 glare.onnx sabit kopyalardır. Modellerin beş sınıfı aynı sırada, giriş 1×3×320×320 ve çıkış 1×9×2100. Her iki ONNX dosyası opset 13 denetimini geçti. Bu kontrol TIDL yürütmesini kanıtlamaz.

## Sentetik sonuçlar

Her grup 40 kare. Her karenin normal, karanlık, bulanık ve parlamalı sürümü aynı iki modele verildi. Bunlar 120 temel görüntüden üretilen 480 örnektir. Güven ve IoU eşikleri 0,50. Parlama altında doğru pul / etiketli pul ve ek kutu sayısı aşağıdadır.

| Grup | V2 | V3 |
|---|---|---|
| prior | 28/35 +0 | 35/35 +1 |
| fresh (529371) | 31/35 +0 | 35/35 +1 |
| extra (15122026) | 30/34 +0 | 34/34 +0 |

fresh için gönderilen raporda V3 ek kutusu yoktu. Yerelde s16_8.jpg üzerinde 0,523 güvenli bir yanlış kutu oluştu. Orijinal fresh görüntüleri pakette yoktu. OpenCV 4.11.0, NumPy 2.2.6, ONNX Runtime 1.22.1 ile yeniden üretildi. Farkın nedenini ayırmak için kaynak karelerin özetlerini frames.json ile karşılaştırın. Özetler dönüşüm öncesi BGR piksel baytlarının SHA-256 değerleridir.

result-* içinde tüm sınıfların scores.csv tablosu ve pul hatalarının yan yana görselleri var. Sol V2, sağ V3. Yeşil doğru, kırmızı kaçan, turuncu yanlış kutu. recheck değeri pul ve segman kutularının IoU değeri en az 0,80 olduğunda işaretlenir. Bu deneysel bayrak ham puanı değiştirmez ve kamera çekimini tetiklemez.

## Aynı fiziksel karelerde doğrulama

Arşivin kökünde Python 3.11–3.13 ile çalışın.

    python3 -m pip install numpy opencv-python onnxruntime pyyaml
    python3 field.py collect --session glare01 --split test
    python3 paired.py physical_v1 sonuc

Boşlukla kareyi dondur. Beş sınıfın kutularını fareyle seç, Enter ile ekle ve Esc ile sınıfı geç. Terminalde e ile kaydet. Q ile çık. Testi bağımsız çekimlerden oluştur. Etiketler elle kontrol edilmeli. İsimde glare geçen dosyalar parlama grubuna girer. Normal çekim için normal01 gibi farklı bir oturum seç. Pulu olmayan ama segmanı görünen kareler de ekle. İki modeli aynı dosyalarda değerlendir. Test karelerini eğitim veya eşik seçimi için kullanma.

## ROI ve fiziksel ölçek

Eğitimden ve testten ayrı sabit referans görüntüsünde, ölçüm düzleminde bilinen uzunluğu kullan. Aşağıdaki 50 değeri örnektir, gerçek milimetre değerini gir.

    python3 src/vision/calibrate.py referans.png 50 aday.json
    python3 paired.py physical_v1 sonuc_roi --roi aday.json
    python3 src/vision/verify_scale.py aday.json kontroller.json TOLERANS_MM onayli.json

İki referans ucuna tıkla, S1 mil, B1 rulman, W1 pul, C1 segman, K1 kapak ve boşluk şeridini seç. ROI filtresi kutu merkezini denetler. İlk karşılaştırma filtresiz yapılır. kontroller.json en az üç farklı kare için frame, size [genişlik,yükseklik], reference_mm ve pixels alanlarını taşıyan nesne listesidir. TOLERANS_MM yerine ekipçe belirlenen sayısal sınırı yaz. Yerel ölçek perspektif ve lens düzeltmesinin yerini tutmaz.

## O1

    python3 board_check.py --model v3

TI ortamında her modele özel derleme çıktısı ve sha256.txt artifacts/v2 ve artifacts/v3 altında olmalı. Doğrulanmış kartta --run ekleyin. Bu araç yalnız hız ve çalışma sağlayıcısını kontrol eder. Kartta aynı test görüntülerinde doğruluk ayrıca kontrol edilmeli.

## Ortak defter

06_DUP4_V2_V3.ipynb ve DUP4-06.zip ortak Drive içinde 01_Notebooks klasöründedir. ZIP iki sürümün PT ve ONNX ağırlıklarını, 120 temel kareyi ve sonuçları içerir. GitHub kopyasında eğitim için gereken model/ dizinini bu ZIP'ten alın. Yeni ağırlıklar ayrı dizine yazılır. field.py preview V3 adayını kullanır. V2 değiştirilmemiştir.
