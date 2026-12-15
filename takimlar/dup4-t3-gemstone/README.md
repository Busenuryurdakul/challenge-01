# Adaptive Assembly Intelligence

DUP4 T3 GEMSTONE, redüktör alt montajında eksik pul veya segman, kısmi oturmuş rulman, sıra ihlali ve doğrulanmadan kapatmayı kart üzerinde, ağ bağlantısı olmadan ayırt eder.

## Problem ve kullanım senaryosu

Manuel montajda eksik, yanlış veya kısmi yerleşen parça sonraki katmanın altında kalır. Son kontrolde ortaya çıkan hata gereksiz söküm ve yeniden işleme üretir. Sistem tek kamerayla operatöre hata kodu, gerekçe ve en az işlemli düzeltme adımı gösterir. Çıkarım T3 Gemstone O1 üzerinde kalacaktır. Sistem emniyet kontrolünün yerine geçmez.

Karar döngüsü Predict, Detect, Recover ve Verify'dır. Ana metrik karar noktası bazlı Micro F1'dir. Bir oturumda birden fazla hata kodu bulunabildiği için oturumun tamamına tek etiket verilmez. Protokol `docs/EVALUATION_PROTOCOL.md` içindedir. Mimari `docs/PROJECT_ARCHITECTURE.md`, algoritma sınırları `docs/ALGORITHMS.md` dosyasındadır.

## Donanım düzeneği

Tek enerjisiz montaj düzeneği ve tek sabit kamera hedeflenir. Kamera USB UVC veya MIPI olacaktır. Kamera henüz bağlanmadığı için düzenek fotoğrafı `docs/` altında yoktur.

Kart: T3 Gemstone O1, AM67A. Referans ortam: T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) ve t3-gem-o1-edgeai 11.0. Kart oturumu bu makinede yoktur. Ayrıntı `docs/O1.md` ve `docs/O1_TEST.md` içindedir.

## Kurulum ve çalıştırma

Referans ortam: T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) + t3-gem-o1-edgeai 11.0.

V1.3 çıkarım hattı henüz kartta çalışmaz. ONNX dosyası bu depoda yoktur. TIDL derlemesi yapılmadı. `requirements.txt` ve `apt.txt` kurulacak satır içermez. `jsonschema` yalnız yerel sözleşme denetimi içindir ve jüri kurulumuna yazılmaz. Geliştirme makinesindeki görüntü paket aralıkları `requirements-vision.txt` dosyasındadır. Bu dosya O1 üzerine kurulmaz.

Takım klasöründen sözleşme denetimi:

```bash
py -3 tests/test_contracts.py
```

Aynı klasörden hazırlık değerlendirmesi. Argüman yokken komut çıkış 2 verir ve `sonuc.json` yazmaz:

```bash
py -3 src/evaluation/calistir_v13.py --test-seti test-seti --cikti <klasör>
```

`degerlendir_v13.sh` aynı `TEST_SETI` ve `CIKTI_DIZINI` değişkenlerini okur. Jüri girişi `degerlendir.sh` olarak kalır. Bu hazırlık o dosyayı değiştirmez. Eski kare/daire denemesi V1.3 ürünü değildir.

Jüri komutu repo kökündendir:

```bash
sudo python3 olcum/calistir.py --takim dup4-t3-gemstone
```

Operatör ekranı yalnız `127.0.0.1` üzerindedir. Varsayılan kapı 8765'tir. Kamera veya model oturumu açmaz:

```bash
py -3 src/ui_server.py --kayit kayitlar
```

## Model

- **Mimari:** Hafif YOLO. Giriş 320×320. Parça sınıfları mil, rulman, pul, segman ve kapaktır. Montaj durumu model sınıfı değildir. Kısmi oturma, kalibrasyon doğrulanırsa OpenCV ile ölçülecektir. Kalibrasyon yokken `gap_mm` null kalır.
- **Model biçimi:** Eğitim PyTorch ve Ultralytics ile Colab üzerinde planlandı. Kart aktarımı ONNX ve ONNX Runtime, hızlandırıcı yolu TIDL olarak seçildi. Bu depoda ağırlık dosyası yoktur.
- **Model dosyaları:** `model/` altında V1.3 ONNX dosyası yoktur.
- **Görev türü:** Montaj hatası tespiti. Çıktı, karar noktasındaki hata kodu kümesidir.
- **Başarım metriği ve gerekçesi:** Karar noktası bazlı Micro F1. Aynı anda birden fazla hata kodu olabildiği için tek oturum etiketi kullanılmaz. MCRA başarısı ve Verify F1 dışındadır.
- **Eğitim verisi:** Aynı düzeneğin özgün oturumları toplanacaktır. Eğitim Google Colab'da, veri Google Drive'da duracaktır. Fiziksel veri henüz toplanmadı. Sentetik çizim, bağımsız kabul seti değildir.
- **Test verisi:** Hedef, sıralı oturumlardır: `frames/`, `expected.json`, `manifest.json`. Oturumlar kümelere bölünmez. Bağımsız fiziksel set henüz yoktur.
- **Eğitim süreci:** Ortam not defteri `training/notebooks/00_environment_setup.ipynb` içindedir. Fiziksel eğitim başlamadı. Kartta eğitim zorunlu değildir.
- **Hızlandırıcıya derleme:** Seçilen yol TIDL'dir. Derleme yapılmadı.
- **Hızlandırıcıda / CPU'da çalışan kısım:** YOLO çıkarımı TIDL üzerinde, geometri, DAMA, ADG ve MCRA ARM CPU üzerinde çalışacak biçimde ayrıldı. Bu ayrım kartta ölçülmedi.
- **Hazır model kullanıldıysa:** Bu depoya V1.3 ağırlığı konmadı. Ultralytics başlangıç ağırlığı kullanılırsa AGPL-3.0 koşulları geçerlidir.

## Sonuçlar

V1.3 hattı için `olcum/calistir.py` sonucu yoktur. FPS, gecikme ve F1 yazılmaz. Geliştirme makinesindeki sentetik kare, fiziksel montaj başarısı değildir.

| | Değer |
|---|---|
| Karar noktası Micro F1 | ölçülmedi |
| FPS | ölçülmedi |
| Gecikme ortalama / p95 (ms) | ölçülmedi |

Hızlandırıcılı ve yalnız CPU karşılaştırması yapılmadı.

## Demo videosu

Demo videosu çekilmedi. Bağlantı yoktur.

## Bu yarışmadaki katkı

Proje bu yarışma için geliştirilmiştir. Özgün katkı, tek redüktör alt montajında dört hata kodunu karar noktası Micro F1 ile ölçmek ve en az işlemli düzeltmeyi eşit maliyetli aramayla önermektir. Ayrıntı `docs/PROJECT_ARCHITECTURE.md` içindedir.

## Kullanılan yapay zekâ araçları

Takım iç belgeleri, veri sözleşmesi ve bu README, Cursor içindeki Grok ile hazırlandı. Model eğitimi bu araçla yapılmadı.

## Takım ve lisans

- **Takım:** DUP4 T3 GEMSTONE
- **Takım Kaptanı:** GitHub kullanıcı adı henüz yazılmadı
- **Üyeler:** GitHub kullanıcı adları henüz yazılmadı. Üç rol vardır: sistem entegrasyonu, karar motoru, görüntü.
- **Danışman:** yok
- **Lisans:** Bu repodaki çalışmalar referans repodaki lisans koşullarına tabidir; [LICENSE](LICENSE) dosyasına bakın.
- **Üçüncü taraf model, veri seti ve kütüphaneler:** Eğitim yığını Ultralytics, PyTorch ve YOLO'dur. Görüntü yığını OpenCV ve NumPy'dir. Aktarım yığını ONNX ve ONNX Runtime'dır. Sürümler jüri `requirements.txt` dosyasına yazılmadı. Üçüncü taraf veri seti kullanılmadı.
