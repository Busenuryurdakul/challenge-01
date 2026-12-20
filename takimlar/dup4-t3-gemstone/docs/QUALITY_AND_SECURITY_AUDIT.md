# Kod kalitesi ve güvenlik denetimi

Denetim `feature/full-integration` ucundaki izlenen `src/` ve `edge/` koduna bakar. Dört bulgu yol bağlama, hata türü ve temsilî kayıt işaretinde giderildi. Çalışma ağacındaki izlenmeyen dosyalar ve `olcum/kontrol.py` değişikliği ürün kodu olarak alınmadı.

## Kritik

Kritik bulgu yoktur. İzlenen kod erişim anahtarı, kişisel e-posta veya `expected.json` sızıntısı taşımaz.

## Yüksek

| Konu | Kanıt | Sonuç |
| --- | --- | --- |
| Eski denemenin jüri betiği sanılması | Çalışma ağacında izlenmeyen `degerlendir.sh` eski denemeyi çağırır. İzlenen jüri betiği yoktur | Bu dosya commit edilirse jüri V1.3 hattını değil eski denemeyi çalıştırır |
| Yerel sürenin kart sonucu sanılması | `src/vision/runtime.py` süre basarsa `yerel_ozet` kayda `o1_olcumu: false` ve `olcum_yeri: yerel` ekler | Sayılar durur. O1 sonucu değildir. Kenar kapısı oturum açmaz ve FPS yazmaz |
| Resmî skorun erken okunması | `model/` ve bağımsız `test-seti/` izlenen ağaçta yoktur | `src/evaluation` bu halde `sonuc.json` bırakmaz. Eski veya sentetik sayı skor değildir |

## Orta

| Konu | Kanıt | Sonuç |
| --- | --- | --- |
| Geniş istisna | `src/edge/inference.py` oturum meta okumasını `ImportError` ve bilinen ONNX Runtime hata türleriyle sınırlar | Eksik paket `onnxruntime_yok`, bozuk dosya `model_acilmadi` olur. Çıkarım başlamaz |
| Göreli model yolu | `edge.init.guvenli_yol` göreli yolu takım köküne bağlar. Kök dışına çıkan göreli yol `model_erisilemedi` verir | Çalışma dizini yolu değiştirmez. Mutlak geçici dosya kenar testinde durur. Depoda bu ONNX yoktur |
| Eksik görüntü paketleri | `requirements.txt` boştur. OpenCV ve ONNX Runtime yalnız `requirements-vision.txt` içindedir | Jüri kurulumu bu paketleri kurmaz. Görüntü modülü içe aktarılmazsa kapı durur. O1 üzerine pip ONNX Runtime kurulmaz |
| Temsilî kaydın üretim sanılması | Temsilî kayıt `kayit_turu.json` içine `temsil: true` ve `uretim: false` yazar. Ekran bu işareti üretim saymaz | Kaynak `camera` olsa da temsilî oturum üretim kaydı değildir. Üretim modu eksik kapıda mesaj uydurmaz |

## Düşük

| Konu | Kanıt | Sonuç |
| --- | --- | --- |
| Sözleşme paketi | `jsonschema==4.26.0` jüri `requirements.txt` dosyasındadır | Temiz kartta yoktu; onsuz değerlendirme `ModuleNotFoundError` ile duruyordu |
| Ekran günlüğü | `src/ui_server.py` istek günlüğünü yazmaz | Sunucu yalnız `127.0.0.1` dinler. Başka adres 403 alır. `expected.json` yolu 404 olur |

## Tutarlı kalan kontroller

- Dört mesaj `src/core/contracts.py` üzerinden şemaya gider.
- `src/core/storage.py` `expected.json` yazmaz.
- Değerlendirme cevabı yalnız `src/evaluation/runner.py` içinde okunur. Karar paketine `error_codes` veya `expected` girerse `gercek_cevap_sizintisi` durdurur.
- Üretim hattı model, kamera veya karar motoru yokken durur.
- `edge/o1_probe.py` `tidl_dogrulandi` değerini false bırakır ve metrik yazmaz.
- İzlenen kaynakta erişim anahtarı veya e-posta bulunmadı.
- Uygulama kodu çalışırken model indirmez.
