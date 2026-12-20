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

V19 ONNX dosyasının yerel yolu `model/v19_best.onnx` olur. AGPL-3.0 dağıtım koşulları karşılanmadığı için ağırlık bu depoya konmaz. Dosya yokken kenar kapısı `model_yok` verir. TIDL derlemesi yapılmadı. Kart üzerindeki TIDL hızlandırması ölçülmedi. `requirements.txt` yalnız `jsonschema==4.26.0` kurar; temiz O1 kartında bu paket yoktur ve mesaj sözleşmesi onsuz açılmaz. `apt.txt` kurulacak satır içermez. Referans ortam OpenCV, NumPy ve ONNX Runtime sağlar. Geliştirme makinesindeki görüntü paket aralıkları `requirements-vision.txt` dosyasındadır. Bu dosya O1 üzerine kurulmaz.

Takım klasöründen sözleşme denetimi:

```bash
py -3 tests/test_contracts.py
```

Aynı klasörden V19 kutu değerlendirmesi:

```bash
py -3 src/degerlendir.py --test-seti kutu-test-seti --model model/v19_best.onnx --sonuc kutu-sonuc.json
```

Karar noktası Micro F1 hazırlığı ayrı durur. Argüman yokken komut çıkış 2 verir ve `sonuc.json` yazmaz:

```bash
py -3 src/evaluation/calistir_v13.py --test-seti test-seti --cikti <klasör>
```

`degerlendir.sh` aynı `TEST_SETI` ve `CIKTI_DIZINI` değişkenlerini okur ve V1.3 çalıştırıcısını çağırır. Kutu F1 bu betikte yazılmaz. Bağımsız sıralı oturum yokken `sonuc.json` yazılmaz.

Jüri komutu repo kökündendir:

```bash
sudo python3 olcum/calistir.py --takim dup4-t3-gemstone
```

Operatör ekranı yalnız `127.0.0.1` üzerindedir. Varsayılan kapı 8765'tir. Kamera veya model oturumu açmaz:

```bash
py -3 src/ui_server.py --kayit kayitlar
```

## Model

- **Mimari:** YOLO11n. Giriş 320×320. Parça sınıfları mil, rulman, pul, segman ve kapaktır. Montaj durumu model sınıfı değildir. Kısmi oturma, kalibrasyon doğrulanırsa OpenCV ile ölçülecektir. Kalibrasyon yokken `gap_mm` null kalır.
- **Model biçimi:** Eğitim PyTorch ve Ultralytics ile yapıldı. Kart aktarımı ONNX ve ONNX Runtime, hızlandırıcı yolu TIDL olarak seçildi. TIDL derlemesi bu depoda yoktur.
- **Model dosyaları:** Yerel ürün dosyaları `model/v19_best.onnx` ve `model/v19_best.pt` olur. Özetler `model/README.md` içindedir. Ağırlıklar AGPL-3.0 koşulları karşılanmadığı için depoya konmaz. V19 ilk tur ağırlığıdır; ikinci tur doğrulama mAP50-95 değerini düşürdüğü için ürün dosyası ilk turdur.
- **Görev türü:** Parça kutusu tespiti. Karar noktası hata kodu ayrı katmandadır.
- **Başarım metriği ve gerekçesi:** Karar noktası bazlı Micro F1. Jüri `degerlendir.sh` V1.3 çalıştırıcısını çağırır. Kutu F1 ayrı ölçümdür; IoU 0,50 ve güven eşiği 0,50. Aynı anda birden fazla hata kodu olabildiği için tek oturum etiketi kullanılmaz. MCRA başarısı ve Verify F1 dışındadır.
- **Eğitim verisi:** Yerelde `training/v19/veri` altında 2.026 eğitim, 172 doğrulama görüntüsü vardır. Ayrıntı `training/v19/OKU.md` içindedir. Video paylaşım izinleri doğrulanmadığı için eğitim görüntüleri bu depoya konmaz.
- **Test verisi:** `kutu-test-seti/` V19 test bölümünün 301 görüntüsüdür. Bu dosyalar yereldeki eğitim paketinin test bölümüyle aynıdır. Video paylaşım izinleri doğrulanmadı. Kaynak envanteri `docs/TEST_IMAGE_SOURCE_INVENTORY.md` içindedir. Bu set kutu F1 içindir. `test-seti/` sıralı montaj oturumu içindir. `manifest.json` fiziksel veri toplanmadığını yazar. `expected.json` henüz yoktur. Sentetik E01–E04 senaryoları `docs/ASSEMBLY_VERIFICATION.md` içindedir ve fiziksel test değildir.
- **Eğitim süreci:** V19, V18 ağırlıklarından iki tur ek eğitimdir. İlk 15 katman sabittir. Betikler `training/v19` içindedir. Kartta eğitim zorunlu değildir.
- **Hızlandırıcıya derleme:** Seçilen yol TIDL'dir. Derleme yapılmadı.
- **Hızlandırıcıda / CPU'da çalışan kısım:** YOLO çıkarımı TIDL üzerinde, geometri, DAMA, ADG ve MCRA ARM CPU üzerinde çalışacak biçimde ayrıldı. Bu ayrım kartta ölçülmedi. Yerel ölçüm CPU üzerindedir.
- **Hazır model kullanıldıysa:** Ultralytics YOLO11n başlangıç ağırlığı kullanıldı. Kaynak Ultralytics YOLO11'dir. Lisans AGPL-3.0'dır. Türev V19 ağırlıkları lisans yükümlülükleri kapanmadan yayımlanmaz. Ayrıntı `docs/MODEL_DISTRIBUTION.md` ve `THIRD_PARTY_NOTICES.md` içindedir.

## Sonuçlar

Jüri `olcum/calistir.py` sonucu bu makinede yoktur. Aşağıdaki sayılar geliştirme makinesinde, CPU üzerinde, `kutu-test-seti/` 301 görüntüsünde ölçüldü. Kart FPS, TIDL ve karar noktası Micro F1 değildir. O1 üzerindeki CPU kayıtları `docs/O1_CPU_KAYITLARI.md` içindedir. `o1_olcumu` false kalır.

| | Değer |
|---|---|
| Kutu F1 (IoU 0,50, güven 0,50) | 0,99807 |
| Doğru / fazla / kaçan kutu | 1295 / 3 / 2 |
| FPS (yerel CPU) | 23,6 |
| Gecikme ortalama / p95 (ms, yerel CPU) | 42,3 / 48,8 |
| Karar noktası Micro F1 | ölçülmedi |

Hızlandırıcılı ve yalnız CPU karşılaştırması kartta yapılmadı.

## Demo videosu

Demo videosu çekilmedi. Bağlantı yoktur.

## Bu yarışmadaki katkı

Proje bu yarışma için geliştirilmiştir. Özgün katkı, tek redüktör alt montajında dört hata kodunu karar noktası Micro F1 ile ölçmek ve en az işlemli düzeltmeyi eşit maliyetli aramayla önermektir. Ayrıntı `docs/PROJECT_ARCHITECTURE.md` içindedir.

## Kullanılan yapay zekâ araçları

Takım iç belgeleri, veri sözleşmesi ve bu README, Cursor içindeki Grok ile hazırlandı. Model eğitimi bu araçla yapılmadı.

## Takım ve lisans

- **Takım:** DUP4 T3 GEMSTONE
- **Takım Kaptanı:** [Busenuryurdakul](https://github.com/Busenuryurdakul) — sistem entegrasyonu, doğrulama, arayüz, veri seti, O1 ve teslim koordinasyonu
- **Üyeler:**
  - [bpengineer](https://github.com/bpengineer) — karar motoru: montaj reçetesi, işlem sırası ve karar kuralları
  - [tabareksaa](https://github.com/tabareksaa) — görüntü işleme: YOLO, kamera ve geometri
  - [gokayys](https://github.com/gokayys) — görsel hazırlık ve genel destek; takıma sonradan katıldı
- **Danışman:** yok
- **Lisans:** Bu repodaki çalışmalar referans repodaki lisans koşullarına tabidir; [LICENSE](LICENSE) dosyasına bakın. MIT metni değiştirilmedi. Ultralytics YOLO11 ve V19 türev ağırlıkları AGPL-3.0 kapsamındadır. MIT metni bu ağırlıkları MIT yapmaz. Birlikte dağıtım kapatılmadı. Uyumluluk iddiası yoktur.
- **Üçüncü taraf model, veri seti ve kütüphaneler:** Eğitim yığını Ultralytics YOLO11, PyTorch ve YOLO'dur. YOLO11 lisansı AGPL-3.0'dır. Görüntü yığını OpenCV (Apache-2.0) ve NumPy (BSD-3-Clause) olur. Aktarım yığını ONNX ve ONNX Runtime olur; geliştirme paketinin lisansı MIT, karttaki TI derlemesi ayrı pakettir. Jüri `requirements.txt` dosyasında yalnız `jsonschema==4.26.0` (MIT) vardır. Üçüncü taraf hazır montaj veri seti kullanılmadı. Yardımcı Wikimedia fotoğraflarının atfı `THIRD_PARTY_NOTICES.md` içindedir. V19 görüntülerinin video paylaşım izinleri doğrulanmadı.
