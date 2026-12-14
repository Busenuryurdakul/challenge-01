# DUP4 • Redüktör montajı için görsel algılama pilotu
## Problem ve kullanım senaryosu
Mil, rulman, pul, segman ve kapak gözlemlerini karar motoruna aktarır. Dört hata senaryosu örnek girdilerle sınanır. Bu dal fiziksel sistem teslimi değildir.
## Donanım düzeneği
Hedef sabit kamera ve AM67A tabanlı O1. Kamera, ölçüm ve TIDL doğrulaması bekleniyor.
## Kurulum ve çalıştırma
Ortak Drive 06_Results/DUP4_V13_Pilot.zip içinden DUP4/model/pilot.onnx dosyasını model/ altına, DUP4/synthetic/images/test ve DUP4/synthetic/labels/test klasörlerini test-seti/images/test ve test-seti/labels/test olarak yerleştirin. Yerel CPU denemesi için Python 3.11–3.13 ortamında aşağıdaki komutları kullanın.

    python -m pip install -r requirements-vision.txt
    python -m unittest discover tests
    TEST_SETI="$PWD/test-seti" CIKTI_DIZINI="$PWD/out" bash degerlendir.sh

[Kamera ve TIDL adımları](docs/VISION.md) • [Colab defteri](training/notebooks/DUP4_Colab.ipynb)
## Model
YOLO11n, 320 × 320, ONNX opset 13. Yerel çıkarım, NMS ve geometri CPU üzerinde. Kartın hızlandırıcı dağılımı ölçülmedi. MobileNetV3-Small yalnızca karşılaştırma içindir.
## Sonuçlar
Sentetik 40 kare ve 176 kutuda güven ≥ 0,50 ve IoU ≥ 0,50 ile nesne Micro F1 1,00. Metrik yanlış ve kaçan kutuları birlikte sayar. Güçlü bulanıklıkta duyarlılık %34,7. Nihai karar noktası F1 ve gerçek verideki sonuçlar bilinmiyor.
## Demo videosu
Ortak pilot arşivinde examples/demo.avi sentetik deneme girdisidir. Fiziksel demo çekilmedi.
## Bu yarışmadaki katkı
Sentetik üretici, beş sınıflı eğitim, geometrik ölçüm, gözlem şeması, karar örnekleri ve çevrimdışı çıkarım.
## Kullanılan yapay zekâ araçları
ChatGPT ve Codex ile kod, sentetik veri üretimi, deneyler, testler ve belgeler hazırlandı.
## Takım ve lisans
DUP4. Özgün kaynaklar referans şablonundaki MIT lisansını izler. Harici varlıklar kendi lisanslarını korur. Ultralytics YOLO (AGPL-3.0), PyTorch ve TorchVision (BSD), OpenCV (Apache-2.0), ONNX (Apache-2.0), ONNX Runtime ve jsonschema (MIT), NumPy (BSD). Ağırlıkların dağıtım koşulları nihai teslimden önce ayrıca incelenmelidir.
