# Kod kalitesi ve güvenlik denetimi

Denetim `feature/full-integration` ucundaki izlenen `src/` ve `edge/` koduna bakar. Kaynak değiştirilmedi. `py -3 -m compileall src edge` sözdizimi hatası vermedi. Çalışma ağacındaki izlenmeyen dosyalar ve `olcum/kontrol.py` değişikliği bu denetime ürün kodu olarak alınmadı.

## Kritik

Kritik bulgu yoktur. İzlenen kod erişim anahtarı, kişisel e-posta veya `expected.json` sızıntısı taşımaz.

## Yüksek

| Konu | Kanıt | Sonuç |
| --- | --- | --- |
| Eski denemenin jüri betiği sanılması | Çalışma ağacında izlenmeyen `degerlendir.sh` eski denemeyi çağırır. İzlenen jüri betiği yoktur | Bu dosya commit edilirse jüri V1.3 hattını değil eski denemeyi çalıştırır |
| Yerel sürenin kart sonucu sanılması | `src/vision/runtime.py` oturum açarsa FPS, P95 ve RAM basabilir | Bu sayılar O1 ölçümü değildir. Kenar kapısı oturum açmaz |
| Resmî skorun erken okunması | `model/` ve bağımsız `test-seti/` izlenen ağaçta yoktur | `src/evaluation` bu halde `sonuc.json` bırakmaz. Eski veya sentetik sayı skor değildir |

## Orta

| Konu | Kanıt | Sonuç |
| --- | --- | --- |
| Geniş istisna | `src/edge/inference.py` oturum açmayı `except Exception` ile kapalı duruma çevirir | Hata `model_acilmadi` veya `onnxruntime_yok` olur. Ayrıntı kaybolur. Çıkarım yine başlamaz |
| Göreli model yolu | `src/vision/runtime.py` varsayılan yolu `model/pilot.onnx` kabul eder. Kalibrasyon `configs/vision.json` okur | Komut takım klasöründen çalışmazsa dosya bulunamaz. Depoda bu ONNX yoktur |
| Eksik görüntü paketleri | `requirements.txt` boştur. OpenCV ve ONNX Runtime yalnız `requirements-vision.txt` içindedir | Jüri kurulumu bu paketleri kurmaz. Görüntü modülü içe aktarılmazsa kapı durur. O1 üzerine pip ONNX Runtime kurulmaz |
| Temsilî kaydın üretim sanılması | `representative` modu örnek reçete ile kayıt yazar ve `temsil` işaretini taşır | Bu kayıt fiziksel montaj değildir. Üretim modu eksik kapıda mesaj uydurmaz |

## Düşük

| Konu | Kanıt | Sonuç |
| --- | --- | --- |
| Sözleşme paketi | `jsonschema` jüri dosyasında yoktur | Yerel testler onu ayrıca ister. Kart kurulumu onu kurmaz |
| Ekran günlüğü | `src/ui_server.py` istek günlüğünü yazmaz | Sunucu yalnız `127.0.0.1` dinler. Başka adres 403 alır. `expected.json` yolu 404 olur |

## Tutarlı kalan kontroller

- Dört mesaj `src/core/contracts.py` üzerinden şemaya gider.
- `src/core/storage.py` `expected.json` yazmaz.
- Değerlendirme cevabı yalnız `src/evaluation/runner.py` içinde okunur. Karar paketine `error_codes` veya `expected` girerse `gercek_cevap_sizintisi` durdurur.
- Üretim hattı model, kamera veya karar motoru yokken durur.
- `edge/o1_probe.py` `tidl_dogrulandi` değerini false bırakır ve metrik yazmaz.
- İzlenen kaynakta erişim anahtarı veya e-posta bulunmadı.
- Uygulama kodu çalışırken model indirmez.
