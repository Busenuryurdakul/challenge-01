# 15 Aralık • Saha hazırlığı

Kamera önizlemesi ve etiketleme için DUP4-Saha.zip dosyasını ayrı klasöre çıkarıp BASLA.md adımlarını izle. Yeni gerçek veri eğitimi için training/notebooks/05_DUP4_GPU.ipynb ile DUP4-Saha.zip ve kendi physical_v1.zip arşivini kullan. 04 önceki eğitim sürümüdür.

Sentetik ölçümleri tekrar üretmek için 03_DUP4_Vision.ipynb ve DUP4-Vision-Final.zip birlikte kullanılır. Bu arşiv 77 testli önceki anlık görüntüdür. Beş saha testiyle güncel toplam 82. Tam test için bu dizinin temiz kopyasında setup.py çalıştır, Final arşivinden model/, pilot.pt, pilot.onnx, independent/ ve synthetic/ öğelerini buraya kopyala. PYTHONPATH=src:. python -m pytest -q tests komutunu çalıştır.

Gerçek görüntüler, kalibrasyon, GPU eğitim sonucu ve O1 doğrulaması bekleniyor. Sentetik skorlar saha kabulü için kullanılamaz.

# 14 Aralık 2026 • YOLO v2 ve Decision Engine

GitHub kopyasında ilk olarak bu dizinde python3 setup.py çalıştırın. Takımın ortak modülleri ve testleri yerel dizine kopyalanır. Ağırlıklar ekip Drive klasöründeki DUP4_14_Aralik_2026.zip arşivinde weights.json ile aynı yollardadır. Arşivi ayrı klasöre açarsanız setup.py adımına ihtiyaç yoktur. Colab için training/notebooks/02_DUP4_14_Aralik.ipynb defterini açın. Ortak klasör kısayolu veya ZIP yüklemesi desteklenir.

RAPOR.md sentetik deneyleri içerir. Ağırlıklardan kişisel dizinler temizlendi. metrics.json içindeki original_sha256 ilk ONNX dosyasına aittir. Dağıtım kopyasında grafiğin eşitliği, PyTorch karşılaştırması ve karar testleri tekrar kontrol edildi. Pilot ile v2 için kod ve test sonuçları bu dizindedir. Gerçek kart, fiziksel ölçüm ve resmî skor bekliyor. Üretim reçetesi kilitlidir.

# DUP4 V1.3 • Yerel karar motoru denemesi

14 Aralık 2026. Paket, yerel takım kodları ve YOLO v2 ONNX modeliyle çalışan ayrı bir prototiptir. Ekip arkadaşının Colab dosyasına erişilmedi. Özgün dosyalarını değiştirmeden yeni bir dizine açın. Ultralytics modelinin lisansı AGPL-3.0.

## Tekrar çalıştırma

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python3.13 -m pip install -r requirements.txt
bash check.sh
```

Yerel çalıştırmada 74 pytest testi ve dokuz yeniden ölçüm kontrolü geçti. tests/test_o1_probe.py içindeki eski model yokluğu varsayımı, dosyanın gerçek varlığını kontrol edecek şekilde güncellendi. Modelsiz durum ayrıca sınandı. results/onnx.json sentetik sample.jpg üzerinde gerçek ONNX çıkarımını içerir. results/ab.jsonl dosyasında 40 bağımsız sentetik gözlemden 160 karar var. Girdi observations.jsonl içindeki kareler ayrı senaryolardır, bu nedenle --independent seçeneğiyle her kare için geçmiş sıfırlanır. Resmî Micro F1 hesaplanmadı.

## Entegrasyon

```bash
export PYTHONPATH="$PWD/src:$PWD"
python3.13 -m algorithms.yolo_integration --image sample.jpg --visible S1 B1 W1 C1 K1 --required shaft_1 bearing_1 washer_1 circlip_1
```

- Beş sınıf configs/class_mapping.json içinde. --visible yalnız örnekte operatör varsayımıdır. Görünürlük yoksa UNKNOWN. --required karar noktasında beklenen parçaları belirtir. Kapak bu örnekte henüz beklenmiyor. Üretimde gerekli parçalar her adımda reçeteden gelmeli.
- configs/recipe.demo.json eski kısa kimlikli örnektir. 0,5 mm yalnız sınır testi için kullanıldı. Çalışan deney reçetesi tests/fixtures/assembly_recipe_mock.json. Üretim adayı configs/assembly_recipe.json doğrulanmadığı için kilitlidir. Eksik boşluk ölçümü belirsizlik üretir.
- A görünür eksik parça, B ek olarak ölçülmüş boşluk, C ve D bağımlılık ve geçmiş kontrolü yapar. D ayrıca kurtarma planı arar. Doğrulama için sonraki kanıtı Engine.verify ile iletin. tests/test_decision13.py içindeki test_recovery bunun çalışan örneğidir.
- Aynı oturumda bir Engine nesnesi kullanın. Her adımda decide(observation, required, affected=...) çağırın. REMOVE ve CHANGE kanıtı siler. Etkilenen parça belirtilmemişse tüm geçmiş doğrulamalar iptal edilir. E03 görünür ihlalden sonra sökme kanıtına kadar korunur. E04 yalnız CLOSE olayıyla ve önceden geçerli kanıt yoksa üretilir. Örtülü parça geçmişten FULL yapılmaz.
- Temsili testte eksik pul için plan oluşturuldu. Eski kare UNVERIFIED kaldı, yeni gözlemle temsili SUCCESS alındı. Segman takma geçişi bulunmayan örnekte NO_VALID_PLAN döndü. Fiziksel işlem kuralı eklenmedi. Kameralı üretim onayı verilmez.

## Gerçek doğrulama için kalanlar

1. Gerçek montajda her parçanın sıra, erişim, takma, sökme ve kapatma kurallarını kaydedin. Boşluk limiti ölçülmeden reçeteyi etkinleştirmeyin.
2. ROI ve ölçeği gerçek kamera karesinde belirleyin. src/vision/calibrate.py ve verify_scale.py ile en az üç bağımsız referansı kontrol edin. Önce ve sonra ayrı zamanlı gözlemleri, operatör olaylarını ve yeni kararı saklayın.
3. Derleme bilgisayarında TI sağlayıcısı ve TIDL_TOOLS_PATH ile aynı modeli en az 20 gerçek eğitim karesiyle derleyin. artifacts dizinini modele eşleyerek karta aktarın. Kartta TI ortamını koruyun. Masaüstü requirements.txt dosyasını karta kurmayın.

```bash
export PYTHONPATH="$PWD/src:$PWD"
python3 -m vision.runtime /veri/kalibrasyon --mode compile --model model/robust.onnx --artifacts artifacts
# O1 üzerinde
python3 board_check.py
python3 board_check.py --run --camera 0
```

Yerel ortam kontrolü results/device.json içinde. Kart komutu 30 kamera karesinde CPU ve TIDL sürelerini ve profil olaylarını kontrol eder. TIDL çalışması, doğruluk ve gerçek kamera performansı ölçülmedi. Profilde hızlandırıcı yürütülmesi tek başına doğruluk kanıtı sağlamaz. Kart çıktıları ayrıca etiketli veriyle karşılaştırılmalı.
