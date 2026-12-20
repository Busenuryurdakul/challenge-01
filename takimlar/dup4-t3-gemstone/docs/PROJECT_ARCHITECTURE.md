# Proje mimarisi

Bu belge V1.3 hattının mevcut sınırıdır. Kart, kamera ve model başarısı yazılmaz.

## Amaç

Tek enerjisiz redüktör alt montajı, tek sabit kamerayla izlenir. Sistem dört hatayı ayırır: eksik pul veya segman (E01), kısmi oturmuş rulman (E02), sıra ihlali (E03) ve doğrulanmadan kapatma (E04). Operatör hata kodunu, gerekçeyi ve en az işlemli düzeltme adımını görür. Sistem emniyet kontrolünün yerine geçmez.

Puan, karar noktasındaki hata kodu kümesinin Micro F1 değeridir. MCRA başarısı ve Verify bu sayıya eklenmez.

## Özgün katkı

- Montaj durumu bir YOLO sınıfı değildir. Beş sınıf parçayı adlandırır. Durum, görünürlük kuralı ve reçete ile karar katmanında kurulur.
- E02 bir geometri ölçüsüdür. Kalibrasyon doğrulanmadan `gap_mm` null kalır. Milimetre limiti reçetededir ve ölçülmeden yazılmaz.
- Düzeltme, eşit maliyetli BFS ile aranır. Her izinli işlem bir maliyet taşır.
- Dört çalışma mesajı dondurulmuş şemalardadır. `expected.json` bu mesajlara ve çıkarım yoluna girmez.

## Teknolojiler

| Katman | Seçim | Bu depodaki durum |
| --- | --- | --- |
| Dil | Python 3.10 | Geliştirme komutları `py -3` ile çalışır |
| Eğitim | PyTorch, Ultralytics, YOLO, Colab | Ortam not defteri var. Fiziksel eğitim yok |
| Görüntü | OpenCV, NumPy | Uyarlama kodu var. Jüri `requirements.txt` boş |
| Kart | ONNX, ONNX Runtime, TIDL, AM67A O1 | Kapılar var. Derleme ve kart oturumu yok |
| Ekran | Statik HTML, CSS ve JavaScript | `127.0.0.1` üzerinden kayıt okur |
| Sözleşme denetimi | jsonschema | Çalışma zamanında da kullanılır. Jüri `requirements.txt` ile kurulur |

TensorFlow, Keras, TFLite, MobileNet, Next.js, FastAPI ve SQLite bu sürümde yoktur. Arama Dijkstra veya A* değildir.

## Sistem

```text
kare
  -> görüntü uyarlaması (Observation)
  -> karar motoru (Decision)
  -> MCRA ve Recover (Recovery)
  -> Verify (Verification)
  -> operatör kaydı
```

`src/app.py` bu dört mesajı taşır. Algoritma yazmaz. `representative` modu örnek reçete ve örnek mesaj kullanır. `production` modu model, kamera, görüntü modülü, karar motoru veya doğrulanmış üretim reçetesi eksikse durur ve mesaj üretmez.

Görüntü bağlantısı `GorselBaglanti.gozlem` içindedir. Modül yokken `gorsel_modul_yok` üretir. Modül verilirse pilot satırları `src/vision/adapter.py` ile Observation 1.3.0 kaydına çevrilir. Karar bağlantısı `KararBaglanti.karar` içindedir ve `karar_motoru_yok` üretir.

O1 kaydı `src/edge/healthcheck.py` içindedir. `cikarim_yapildi` false ve `metrik` null kalır. `edge/o1_probe.py` dosya izi arar. `tidl_dogrulandi` false kalır.

Değerlendirme `src/evaluation/` altındadır. A, B, C ve D aynı karar noktalarında puanlanır. Hazır `sonuc.json` gövdesi D deneyinin Micro F1 değeridir. Jüri hâlâ `degerlendir.sh` çağırır. Hazırlık betiği `degerlendir_v13.sh` dosyasıdır.

## Tamamlanan modüller

- Dört mesaj şeması, sınıf eşlemesi ve sözleşme testleri
- Montaj reçetesi. Üretim kapısı doğrulanmamış reçeteyle açılmaz
- Durum grafiği, MCRA, Recover ve Verify
- Oturum veri denetimi
- O1 ve kenar kapıları
- A–D metrikleri ve değerlendirme çalıştırıcısı
- Merkezi uygulama ve canlı operatör ekranı
- Görüntü satırlarının Observation şemasına uyarlanması
- O1 test kontrol listesi

## Bekleyen modüller

- Karar motoru: Predict, Detect, DAMA ve ADG
- Fiziksel eğitim verisi ve bağımsız sıralı test oturumları
- Depoda V1.3 ONNX dosyası, TIDL derlemesi ve kart oturumu
- Tek kamera bağlantısı ve doğrulanmış piksel–milimetre ölçeği
- `degerlendir.sh` dosyasının V1.3 hattına bağlanması
- Karar noktası Micro F1, FPS, P95 ve RAM ölçümü
