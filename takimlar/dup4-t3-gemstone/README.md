# Adaptive Assembly Intelligence

DUP4 T3 GEMSTONE, redüktör alt montajında eksik pul veya segman, kısmi oturmuş rulman, sıra ihlali ve doğrulanmadan kapatmayı kart üzerinde, ağ bağlantısı olmadan ayırt eder.

## Problem ve kullanım senaryosu

Manuel montajda eksik, yanlış veya kısmi yerleşen parça sonraki katmanın altında kalır. Son kontrolde ortaya çıkan hata gereksiz söküm ve yeniden işleme üretir. Sistem tek kamerayla operatöre hata kodu, gerekçe ve en az işlemli düzeltme adımı gösterir. Çıkarım T3 Gemstone O1 üzerinde kalır. Sistem emniyet kontrolünün yerine geçmez.

Karar döngüsü Predict, Detect, Recover ve Verify'dır. Ana metrik karar noktası bazlı Micro F1'dir. Bir oturumda birden fazla hata kodu bulunabildiği için oturumun tamamına tek etiket verilmez. Protokol `docs/EVALUATION_PROTOCOL.md` içindedir.

## Donanım düzeneği

Tek enerjisiz montaj düzeneği ve tek sabit kamera hedeflenir. Kamera USB UVC veya MIPI olacaktır. Kamera henüz bağlanmadığı için düzenek fotoğrafı `docs/` altında yoktur.

Kart: T3 Gemstone O1, AM67A. Referans ortam: T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) ve t3-gem-o1-edgeai 11.0.

## Kurulum ve çalıştırma

Referans ortam: T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) + t3-gem-o1-edgeai 11.0.

V1.3 çıkarım hattı henüz kartta çalışmaz. ONNX ve TIDL aktarımı yapılmadı. `requirements.txt` ve `apt.txt` boştur. Sözleşme denetimi takım klasöründen çalışır:

```bash
py -3 tests/test_contracts.py
```

`degerlendir.sh` şu anda önceki yerel şekil denemesini çalıştırır. Bu deneme V1.3 ürünü değildir. Sıralı oturum test seti ve montaj hatası F1'si yazılınca bu betik o hatta bağlanacaktır.

```bash
# test-seti/ ile mevcut betik (repo kökünden; önceki denemeyi ölçer)
sudo python3 olcum/calistir.py --takim dup4-t3-gemstone
```

## Model

- **Mimari:** Hafif YOLO. Giriş 320×320. Parça sınıfları mil, rulman, pul, segman ve kapaktır. Montaj durumu model sınıfı değildir. Kısmi oturma OpenCV ile ROI üzerinde ölçülecektir.
- **Model biçimi:** Eğitim PyTorch ve Ultralytics ile yapılacaktır. Kart aktarımı ONNX ve ONNX Runtime, hızlandırıcı yolu TIDL olarak seçildi. Dosya henüz üretilmedi.
- **Model dosyaları:** V1.3 modeli `model/` altında yoktur. Klasördeki `agirliklar.json` önceki şekil denemesine aittir.
- **Görev türü:** Montaj hatası tespiti. Çıktı, karar noktasındaki hata kodu kümesidir.
- **Başarım metriği ve gerekçesi:** Karar noktası bazlı Micro F1. Aynı anda birden fazla hata kodu olabildiği için tek oturum etiketi kullanılmaz. MCRA başarısı F1 dışındadır.
- **Eğitim verisi:** Aynı düzeneğin özgün oturumları toplanacaktır. Eğitim Google Colab'da, veri Google Drive'da duracaktır. Veri henüz toplanmadı. Sentetik veri yalnız eğitim desteği olabilir. Bağımsız kabul gerçek çekim olacaktır.
- **Test verisi:** Hedef, sıralı oturumlardır: `frames/`, `expected.json`, `manifest.json`. Oturumlar kümelere bölünmez. Bu set henüz yoktur. `test-seti/` içindeki kare ve daire görüntüleri önceki denemeye aittir.
- **Eğitim süreci:** Başlamadı. Betikler `training/` altında olacaktır. Kartta eğitim zorunlu değildir.
- **Hızlandırıcıya derleme:** Seçilen yol TIDL'dir. Derleme yapılmadı.
- **Hızlandırıcıda / CPU'da çalışan kısım:** YOLO çıkarımı TIDL üzerinde, geometri, DAMA, ADG ve MCRA ARM CPU üzerinde çalışacak biçimde ayrıldı. Bu ayrım kartta ölçülmedi.
- **Hazır model kullanıldıysa:** V1.3 için hazır model seçilmedi.

## Sonuçlar

V1.3 hattı için `olcum/calistir.py` sonucu yoktur. FPS, gecikme ve F1 yazılmaz.

| | Değer |
|---|---|
| Karar noktası Micro F1 | ölçülmedi |
| FPS | ölçülmedi |
| Gecikme ortalama / p95 (ms) | ölçülmedi |

Hızlandırıcılı ve yalnız CPU karşılaştırması yapılmadı.

## Demo videosu

Demo videosu çekilmedi. Bağlantı yoktur.

## Bu yarışmadaki katkı

Proje bu yarışma için geliştirilmiştir.

## Kullanılan yapay zekâ araçları

Takım iç belgeleri, veri sözleşmesi ve bu README, Cursor içindeki Grok ile hazırlandı. Model eğitimi bu araçla yapılmadı.

## Takım ve lisans

- **Takım:** DUP4 T3 GEMSTONE
- **Takım Kaptanı:** GitHub kullanıcı adı henüz yazılmadı
- **Üyeler:** GitHub kullanıcı adları henüz yazılmadı. Üç rol vardır: sistem entegrasyonu, karar motoru, görüntü.
- **Danışman:** yok
- **Lisans:** Bu repodaki çalışmalar referans repodaki lisans koşullarına tabidir; [LICENSE](LICENSE) dosyasına bakın.
- **Üçüncü taraf model, veri seti ve kütüphaneler:** Seçilen eğitim yığını Ultralytics, PyTorch ve YOLO'dur. Görüntü yığını OpenCV ve NumPy'dir. Aktarım yığını ONNX ve ONNX Runtime'dır. Sürümler `requirements.txt` içine henüz yazılmadı. Üçüncü taraf veri seti kullanılmadı.
