# DUP4 V1.3 • Görsel algılama pilotu

Ortak Drive klasöründeki 06_Results/DUP4_V13_Pilot.zip dosyası test görüntülerini, ağırlıkları ve ONNX dosyalarını içerir. Arşivdeki DUP4/ dizinini kullanın. Gerçek kartta ölçüm ve yarışma entegrasyonu bekleniyor. Kamera, geometrik kalibrasyon ve TIDL komutları aşağıdadır.

# DUP4 • Redüktör montajı / V1.3
DUP4 — görüntü işleme, kamera ve aktarım. Pilot yalnız sentetik çizimler üzerinde eğitildi. Üretim onayı vermez. Ortak depoda hedef dizin takimlar/dup4-t3-gemstone/, görev dalı feature/ai-vision. Ortak şemalara yazmadan önce alan adlarını Karar ekibiyle eşleştirin. Buradaki kimlikler ve eşikler örnektir.

## 1. Bilgisayarda çevrimdışı deneme
Python 3.11–3.13 ile paketin kök dizininde çalışın. Bağımlılık kurulumu için internet gerekir. Sonraki çıkarım yereldir.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements-vision.txt
    python -m unittest discover tests -v
    python -m src.vision.runtime synthetic/images/test/s16_0.jpg --out kare.jsonl
    python -m training.evaluate
    python -m training.stress

JSONL her karede detections ve observations listelerini taşır. Karar motoruna yalnız observations öğeleri verilir. Örnek kutu sırası sol, üst, sağ, alt (son iki sınır hariç). Eksen yalnız mil için kontur PCA tahminidir, simetrik parçalarda yön belirsizdir. Modelin sayısal sınıf sırası configs/class_mapping.json içindedir. Aynı sınıfın tekrarı için ayrık ROI ve ayrı kimlik kullanın. Eşleşmeyen veya çoklu kutular kesin yokluk sayılmaz. Geçerli görünürlük bilgisi verilmediğinde UNKNOWN üretilir. Gözlemler montaj durumu içermez.

## 2. Fiziksel çekim ve ölçüm
Sabit kamera, yumuşak dağınık ışık ve kilitli netlik kullanın. Pul ve segmanın ayırt edildiğini ve rulman boşluğunun yandan görüldüğünü kontrol edin. Kamerayı hareket ettirirseniz ROI ve ölçeği yeniden ölçün. Örnek başlangıç ayarı 1280 × 720. Önce kamera için OpenCV VideoCapture ile kaydedilmiş gerçek bir referans kare sağlayın.

    python -m src.vision.capture 0 referans.png
    python -m src.vision.calibrate referans.png 25.0 configs/tezgah.json
    python -m src.vision.runtime 0 --config configs/tezgah.json --out kamera01.jsonl --limit 300
    python -m src.vision.runtime kayit.mp4 --config configs/tezgah.json --out video01.jsonl

25.0 yalnız örnek. Görüntüde gerçek uzaklığı bilinen iki noktayı tıklayın. Aynı düzlemde ve ölçüm yönünde referans kullanın. Sırayla S1, B1, W1, C1 ve K1 bölgelerini, ardından yalnız rulman boşluğunun iki yatay kenarını içeren dar bandı seçin. Her seçimi Enter ile bitirin. Gerçek bağlantı adlarını reçeteden alın. Araç yerel doğrusal ölçek hesaplar, mercek distorsiyonu veya perspektif düzeltmesi yapmaz. Farklı bilinen boşluklarda kumpasla karşılaştırıp hata toleransı karşılanırsa validated alanını true yapın. Ölçek doğrulanmamış, kenarlar yetersiz veya görünürlük belirsizse gap_mm null kalır. Sıfır boşluğu görünmeyen tek kenardan çıkarmayın.

Olaylar otomatik uydurulmaz. Operatör veya güvenilir geçiş modülü observe fonksiyonuna event ve visible haritası sağlar. Varsayılan yalnız OBSERVE. Kapağın görünmesi CLOSE sayılmaz. Bağlantı bölgesinin boş olduğu ayrıca doğrulanınca confirmed_absent kullanılır. tests/E01–E04.json örnekleri karar entegrasyonunu gösterir. decision_demo ekibin tam DAMA/ADG/MCRA sistemi değildir. Test verisi bağımsız karar motoruna girdi yapılmaz. Kamera akışı için her oturumda session_id ve çıktı dosyasını değiştirin. MIPI için üreticinin doğrulanmış GStreamer hattını appsink ile bitirerek kaynak olarak verin ve --gst ekleyin. Yanlış çözünürlükte işlem durur.

## 3. Eğitim
Gerçek çekimler için training/notebooks/DUP4_Colab.ipynb dosyasını Colab'a yükleyin. İlgili veri düzeni not defterindedir. Kart testi öncesi gerçek eğitim kapalıdır. Ayrı Colab oturumunda çalışır. Yerel sentetik çalışmayı yeniden üretmek için boş bir çalışma kopyasında şunları kullanın.

    python -m pip install -r training/requirements.txt
    python training/pilot.py yolo11n.pt
    python -m training.export
    python training/mobile.py mobilenet_v3_small-047dcff4.pth
    python -m training.stress

İlk ağırlıklar https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt ve https://download.pytorch.org/models/mobilenet_v3_small-047dcff4.pth . Pilot eğitiminde ilk 10 blok donduruldu. train/val/test sırasıyla 140/20/40 resim. Aynı çizim kuralları nedeniyle test kolaydır. MobileNet yalnız gerçek kutudan kesilmiş 96 piksel RGB parça alır, ImageNet ortalama ve standart sapmasıyla normalize edilir. Boş bölgeyi tanımaz. Eğitim sonuçları results altındadır. Ultralytics modelinin paylaşımı ve kullanımı için AGPL-3.0 koşullarını ve yarışma kurallarını kontrol edin.

## 4. O1 ve TIDL
Hedef AM67A. Proje belgesindeki OS Minimal v2026.1 ve t3-gem-o1-edgeai 11.0 sürümlerini kartta teyit edin. Kartın hazır TI ortamına standart pip onnxruntime kurmayın. TI sürümü ve araç takımı aynı SDK ailesinden olmalı. Derleme, üreticinin desteklediği x86 Linux ortamında yapılır. SOC değerini ilgili SDK'nın AM67A eşlemesinden alın. TIDL_TOOLS_PATH ayarlanmış ve TI ONNX Runtime yüklü olmalı.

    python -c "import onnxruntime as o; print(o.get_available_providers())"
    python -m src.vision.runtime GERCEK_EGITIM_KARELERI --mode compile --model model/pilot.onnx --artifacts artifacts01

Bu, beş sınıflı pilotun operatör denemesidir. Ayrı klasöre 20–50 temsili eğitim karesi koyun. INT8 kalibrasyonu ile piksel/mm ölçümü farklı işlemlerdir. Çıktı klasörü yeni olmalı. Raporlardan TIDL'e geçen alt grafikler ve CPU'da kalan işlemleri kontrol edin. Sabit biçim 1×3×320×320, RGB /255, dolgu 114, çıktı 1×9×2100. NMS ve geometri CPU üzerinde. ONNX, artifacts01 ve kaynak kodunu karta kopyalayın. SDK ortamını etkinleştirdikten sonra aynı kayıt üzerinde iki yol çalıştırın.

    python -m src.vision.runtime kayit.mp4 --config configs/tezgah.json --limit 500 --out cpu.jsonl
    python -m src.vision.runtime kayit.mp4 --config configs/tezgah.json --mode tidl --artifacts artifacts01 --limit 500 --out tidl.jsonl

Sağlayıcı veya model özeti eşleşmezse çalıştırma kesilir. Yalnız sağlayıcı görünmesi hızlandırma kanıtı değildir. Profil, derleyici özeti, sınıf bazlı F1 değişimi, ölçüm hatası, hatalı kapatma sayısı, FPS, P95, tepe RAM ve kesintisiz çalışma süresini kaydedin. CPU fallback raporlanmalıdır. Nihai model değişince yeniden derleyin. Yerel süreler kart sonucu değildir. Kartta çalıştırma ve gerçek kamera doğrulaması henüz yapılmadı.
