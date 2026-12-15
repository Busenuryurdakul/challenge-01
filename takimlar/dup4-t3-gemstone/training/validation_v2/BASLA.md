# DUP4 • Saha hazırlığı

Mac Terminal'de arşivden çıkardığın klasöre geç. Python 3.11–3.13 ile aşağıdaki komutları sırayla çalıştır.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install numpy opencv-python onnxruntime pyyaml
    python field.py sample
    python field.py preview

sample komutu sentetik kareyi işler ve preview.jpg oluşturur. preview kamerayı açar. İlk kullanımda macOS kamera izni isteyebilir. Q ile çık. Kamera yerine video için komuta --source kayit.mp4 ekle. Kutular pilot model tahminidir. Bu araç montaj onayı vermez ve milimetre ölçmez.

## Veri toplama

    python field.py collect --session cekim01 --split train

Boşluk tuşuyla görüntüyü dondur. Sırayla mil, rulman, pul, segman ve kapak için görünür parçaların kutularını fareyle çiz. Her kutuyu Enter ile ekle, Esc ile sonraki sınıfa geç. Görünmeyen sınıfı doğrudan Esc ile atla. Terminalde e yazıp Enter ile kaydet. Q ile bitir. Reddedilen kare saklanmaz. Her yeni bağımsız çekim için yeni oturum adı kullan. Aynı video için yeni ad verme.

PDF hedefi 200–300 özgün kare. Örnek plan olarak eşit sayıda kare içeren 10 bağımsız oturumun 7’sinde train, birinde val, ikisinde test kullan. Normal ve E01–E04 örneklerini, ışığı, açıyı, yansımayı, örtüşmeyi ve bulanıklığı çeşitlendir. Hata kodlarını YOLO sınıfı olarak girme. Olay ve karar etiketleri ayrıca tutulmalı. Testi gerçek görüntülere ayır. Buse Nur etiketleri kontrol etsin.

    python field.py pack

Oturumlar, piksel kopyaları, etiketler ve kutular denetlenir. Araç fiziksel kaynağı veya etiketin anlamını doğrulayamaz. physical_v1.zip mevcutsa üzerine yazılmaz. Dosyayı önce arşivle. Colab'da 05_DUP4_GPU.ipynb defterini aç. Önce DUP4-Saha.zip, sonra physical_v1.zip seç. Veri sayımını incele. İkinci kod hücresi GPU eğitimini başlatır. Sonuç arşivi oturum kapanmadan indirilmelidir.

## Sınırlar

Fiziksel kamerada odak eşiği, her yuva için ROI ve ölçek ayrı doğrulanmalı. O1/TIDL, gerçek test, ortak kabul ve pilotun sahadaki başarımı bekliyor. Bu paket saha aracını içerir. Tam proje ayrı arşivdedir.
