# Teslim paketi

19 Aralık 2026 güncellemesi: insan doğrulaması biten 13 kare geliştirme ölçümüdür. Sentetik oldukları, hata pozitifi içermedikleri ve daha önce geliştirmede kullanıldıkları için resmî bağımsız Micro F1 yerine geçmez. k03 T01 ve T02 etiket çelişkisi yeniden insan incelemesindedir. Fiziksel çekim listesi `docs/FIZIKSEL_CEKIM_SENARYOLARI.md` içindedir. Kalan teslim işi fiziksel sıralı oturum, kart `sonuc.json` değeri, O1 FPS/P95/RAM ve demo videosudur.

Bu liste izlenen `feature/full-integration` ağacına bakar. Eski kare/daire denemesi teslim kanıtı değildir. Fiziksel kart sonucu yoktur.

## Zorunlu teslim dosyaları ve klasörleri

| Konu | Mevcut durum | Eksik gereklilik | Doğrulama |
| --- | --- | --- | --- |
| `README.md` | Türkçe ve şablon başlıkları duruyor | Kaptan ve üye GitHub adları boş | Başlıklar `sablon/README.md` ile karşılaştırılır |
| `LICENSE` | MIT gövdesi duruyor | Üçüncü taraf ağırlık lisansı birlikte çözülmedi | `docs/LICENSE_AND_DEPENDENCIES.md` |
| `src/` | Uygulama, kenar, kurtarma, değerlendirme ve görüntü uyarlaması var | Karar motoru bağlanmadı | `py -3 tests/test_app.py` |
| `requirements.txt`, `apt.txt` | Kurulacak satır yok | Sabit sürüm gerekirse `paket==sürüm` ve `paket=sürüm` | `olcum/kontrol.py` bağımlılık kuralı. Bu kopyadaki `kontrol.py` değiştirilmiş olduğu için çalıştırılmadı |
| `docs/` | Mimari, algoritma, O1, lisans ve test planı var | Düzenek fotoğrafı yok | Dosya listesi |
| `degerlendir.sh` | İzlenen ağaçta yok | Jüri bu adı çalıştırır | `olcum/calistir.py` eksik dosyada `eksik_dosya` döner |
| `model/` | İzlenen klasör yok | V1.3 ONNX veya üç alanlı `indir.txt` | `kontrol.py` model kuralı |
| `test-seti/` | İzlenen klasör yok | Eğitimde kullanılmamış sıralı oturum | `manifest.json` ve `expected.json` yalnız puanlama içindir |

## O1 kartına aktarılacak dosyalar

| Konu | Mevcut durum | Eksik gereklilik | Doğrulama |
| --- | --- | --- | --- |
| Takım ağacı | `src/`, `configs/`, `edge/o1_probe.py`, O1 belgeleri ve kenar testleri kopyalanabilir | Kart oturumu yok | `docs/O1_TEST.md` |
| Kurulum | `requirements.txt` boş | TI ortamına pip `onnxruntime` kurulmaz | Kartta `source /opt/t3-edgeai-env` |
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
