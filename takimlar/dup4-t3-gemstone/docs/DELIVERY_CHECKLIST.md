# Teslim paketi

Bu liste izlenen `feature/full-integration` ağacına bakar. Eski kare/daire denemesi teslim kanıtı değildir. Fiziksel kart sonucu yoktur.

## Zorunlu teslim dosyaları ve klasörleri

| Konu | Mevcut durum | Eksik gereklilik | Doğrulama |
| --- | --- | --- | --- |
| `README.md` | Türkçe ve şablon başlıkları duruyor | Kaptan adı yazıldı. Dört kişilik ekipte üç üyenin GitHub adları boş | Başlıklar `sablon/README.md` ile karşılaştırılır |
| `LICENSE` | MIT gövdesi duruyor | Üçüncü taraf ağırlık lisansı birlikte çözülmedi | `docs/LICENSE_AND_DEPENDENCIES.md` |
| `src/` | Uygulama, kenar, kurtarma, değerlendirme, görüntü uyarlaması ve karar paketi var | `hazir()` yalnız doğrulanmış üretim reçetesiyle true olur. Bugünkü reçete `UNVERIFIED` olduğu için `recete_dogrulanmadi` ile durur | `py -3 tests/test_app.py` |
| `requirements.txt`, `apt.txt` | `requirements.txt` yalnız `jsonschema==4.26.0`; `apt.txt` boş | Yok | `olcum/kontrol.py` bağımlılık kuralı |
| `docs/` | Mimari, algoritma, O1, lisans ve test planı var | Düzenek fotoğrafı yok | Dosya listesi |
| `degerlendir.sh` | V1.3 çalıştırıcısını çağırır | Bağımsız oturum yokken `sonuc.json` yazılmaz | Çıkış 0 yalnız geçerli `sonuc.json` ile geçerlidir |
| `model/` | `README.md` boyut ve SHA256 yazar. Ağırlık depoya konmaz | AGPL-3.0 dağıtımı çözülmedi. TIDL derlemesi yok | Dosya yokken kenar kapısı `model_yok` verir |
| `test-seti/` | Manifest fiziksel veri olmadığını yazar | Sıralı oturum ve `expected.json` yok | Kutu seti `kutu-test-seti/` altındadır |

## O1 kartına aktarılacak dosyalar

| Konu | Mevcut durum | Eksik gereklilik | Doğrulama |
| --- | --- | --- | --- |
| Takım ağacı | `src/`, `configs/`, `edge/o1_probe.py`, O1 belgeleri ve kenar testleri kopyalanabilir | Kart oturumu yok | `docs/O1_TEST.md` |
| Kurulum | `requirements.txt` yalnız `jsonschema==4.26.0` | TI ortamına pip `onnxruntime` kurulmaz | Kartta `source /opt/t3-edgeai-env` |
| Ağırlık | Depoda yok | 1×3×320×320 ONNX, beş sınıf sırası | `src/edge/inference.py` dosya yokken `model_yok` verir |

## Model ve bağımsız test seti

| Konu | Mevcut durum | Eksik gereklilik | Doğrulama |
| --- | --- | --- | --- |
| Model | Depoda ONNX ve `.pt` yok | Dosya `model/` altında veya HuggingFace ya da Kaggle `indir.txt` satırında, SHA256 ile | İndirme adresi şartname md. 4 ile sınırlıdır |
| Test seti | Bağımsız sıralı oturum yok | `frames/`, `expected.json`, `manifest.json`. Eğitim görüntüsü bu kümeye girmez | `src/evaluation/` resmi kapısı `bagimsiz_test_yok` ile durur |
| Metrik | Karar noktası Micro F1 seçildi | Ölçülmüş `sonuc.json` yok | Payda sıfırsa gövde yazılmaz |

## `degerlendir.sh` geçiş koşulları

Betik ancak şu kapılar birlikte hazırsa jüri adına bağlanır:

- İzlenen `degerlendir.sh` V1.3 çalıştırıcısını çağırır. Eski deneme betiği bağlanmaz.
- Bağımsız manifest eğitim görüntüsü içermez.
- V1.3 ONNX girdi boyutu 1×3×320×320 olur.
- Karar motoru `karar_motoru_yok` üretmez.
- Üretim reçetesi doğrulanır.
- A–D aynı karar noktalarında hesaplanır. `sonuc.json` gövdesi D deneyinin Micro F1 değeridir.
- Betik çıkış 0 yalnız geçerli `sonuc.json` yazılırsa kullanılır.

Bugün `degerlendir_v13.sh` hazırlıktır ve bu koşullar yokken resmi sonuç bırakmaz.

## Eski denemenin arşivlenmesi

| Konu | Mevcut durum | Eksik gereklilik | Doğrulama |
| --- | --- | --- | --- |
| Eski dosyalar | Çalışma ağacında izlenmeyen kare/daire denemesi duruyor | V1.3 modeli ve bağımsız set yokken arşiv uygulanmaz | `docs/ARSIV_PLANI.md` |
| Kanıt | Eski deneme uygunluk kanıtı değildir | Arşiv, jüri yollarını boşaltmadan önce yedekler | Arşivden sonra `degerlendir.sh` hâlâ V1.3 hattını çağırır |

## Lisans ve bağımlılık

| Konu | Mevcut durum | Eksik gereklilik | Doğrulama |
| --- | --- | --- | --- |
| Takım lisansı | MIT gövdesi duruyor | Ağırlık lisansı MIT metne girmez | `LICENSE` ile `sablon/LICENSE` gövdesi |
| Üçüncü taraf | NumPy, OpenCV, ONNX Runtime ve Ultralytics adları yazıldı | AGPL-3.0 birlikte dağıtımı çözülmedi. Uyumluluk iddiası yoktur | `docs/LICENSE_AND_DEPENDENCIES.md` |
| O1 | Pip ONNX Runtime TI derlemesini bozabilir | `requirements-vision.txt` karta kurulmaz | Kart sağlayıcı listesi hızlandırma kanıtı değildir |

## Nihai GitHub paylaşımı ve başvuru

| Konu | Mevcut durum | Eksik gereklilik | Doğrulama |
| --- | --- | --- | --- |
| Dal | `feature/full-integration` gönderildi | `main` ile birleştirme bu listede yoktur | Uzak dal ucu |
| Başvuru | Form ve video teslim edilmedi | Fork bağlantısı ve 30–90 saniyelik video | Referans README madde 5. Tarih 20 Aralık 2026 23.59 olarak yazılır. Şartname çelişirse şartname geçerlidir |
| Demo | Çekilmedi | `docs/DEMO_SCENARIO.md` akışı kartta uygulanır | Video bağlantısı README demo başlığına yazılır |
