# Yarışma uygunluk denetimi

Bu not `feature/full-integration` üzerindeki izlenen takım ağacını referans repo ile karşılaştırır. Şartname ile referans repo çelişirse şartname geçerlidir. Şartname PDF bu oturumda yeniden açılmadı. Eski kare/daire denemesi kanıt değildir. `olcum/kontrol.py` bu çalışma kopyasında değiştirilmiş olduğu için çalıştırılmadı.

Kaynaklar: repo kökü `README.md`, `sablon/README.md`, `sablon/LICENSE`, `olcum/README.md`, `olcum/calistir.py`.

| Madde | Durum | Kaynak | Kanıt | Kalan iş |
| --- | --- | --- | --- | --- |
| Zorunlu dosya ve klasörler | KISMEN HAZIR | Kök README takım ağacı. `olcum/calistir.py` `ZORUNLU_DOSYALAR`. `olcum/kontrol.py` `zorunlu_dosyalari_denetle` | İzlenen ağaçta `README.md`, `LICENSE`, `src/`, `requirements.txt`, `apt.txt`, `docs/`, `training/` var. `degerlendir.sh`, `model/` ve `test-seti/` yok | Bu üç yolu V1.3 içeriğiyle eklemek. Eski deneme dosyaları bu eksikliği kapatmaz |
| Takım klasörü yapısı | KISMEN HAZIR | Kök README. `sablon/README.md` açıklaması. `kontrol.py` klasör adı kuralı | Klasör adı `dup4-t3-gemstone`. `src/` dolu. Şablon dışı `configs/`, `schemas/`, `edge/`, `ui/` V1.3 hattına aittir | Jüri yolları `degerlendir.sh`, `model/`, `test-seti/` hâlâ yok |
| Türkçe README | TAMAMLANDI | `sablon/README.md`: resmî dil Türkçe, `##` başlıkları silinmez | Takım README Türkçedir ve şablondaki dokuz `##` başlığı durur | Yok |
| Lisans gereklilikleri | KISMEN HAZIR | Kök README lisans bölümü. `sablon/LICENSE`. `kontrol.py` `lisansi_denetle`: gövde aynı kalır, Copyright satırı değişebilir | `LICENSE` MIT gövdesindedir. Copyright `DUP4 T3 GEMSTONE` olarak doldurulmuştur. Üçüncü taraf adları `docs/LICENSE_AND_DEPENDENCIES.md` içindedir | Ultralytics ağırlığı AGPL-3.0 ile takımın MIT metni birlikte çözülmedi. Uyumluluk iddiası yoktur |
| Kişisel bilgi denetimi | KISMEN HAZIR | `sablon/README.md` şartname md. 8. `kontrol.py` `dosyalari_tara` gizli anahtar arar | README ad-soyad yazmaz. Kaptan ve üye alanları GitHub adı bekler ve `henüz yazılmadı` der. Takım belgelerinde e-posta adresi araması boş döndü | `kontrol.py` gizli bilgi taraması bu kopyada çalıştırılmadı |
| O1 ve çevre birimi | BEKLIYOR | Kök README: en az bir çevre birimi, çıkarım kartta. Referans imaj OS Minimal v2026.1 ve `t3-gem-o1-edgeai` 11.0 | `docs/O1.md` ve `docs/O1_TEST.md` kart adımlarını yazar. Kapılar `src/edge/` altındadır. `tidl_dogrulandi` false kalır. Kamera bağlanmadı | Kart oturumu, overlay, kamera düğümü ve TIDL derlemesi |
| Çevrimdışı çalışma | KISMEN HAZIR | `olcum/README.md`: kurulum internet açık, `degerlendir.sh` internetsiz. `sablon/README.md` aynı kuralı yazar | `requirements.txt` ve `apt.txt` kurulacak satır içermez. Uygulama kodu model indirmez | Kartta internetsiz `degerlendir.sh` koşusu yok |
| Model dosyaları | BEKLIYOR | Kök README `model/` ve `indir.txt`. `kontrol.py` `modeli_denetle`. İzinli adresler HuggingFace ve Kaggle | İzlenen `model/` klasörü yok. Depoda ONNX veya `.pt` yok | V1.3 dosyasını `model/` altına koymak veya üç alanlı `indir.txt` yazmak |
| Bağımsız test seti | BEKLIYOR | Kök README: eğitim verisi `test-seti/` içine konmaz. `olcum/README.md` boş kümeyi hata sayar | İzlenen `test-seti/` yok. V1.3 hedefi sıralı oturumdur: `frames/`, `expected.json`, `manifest.json` | Eğitimde kullanılmamış sıralı oturum seti |
| `degerlendir.sh` | BEKLIYOR | `olcum/README.md` ve `sablon/degerlendir.sh`. Jüri bu adı çalıştırır | İzlenen `degerlendir.sh` yok. `degerlendir_v13.sh` hazırlık betiğidir ve jüri girişinin yerine geçmez | V1.3 hattını `degerlendir.sh` adına bağlamak |
| `sonuc.json` ve başarı metriği | KISMEN HAZIR | `olcum/README.md`: `metrik_adi` ve `metrik_degeri` zorunlu. Metriği takım seçer | README metriği karar noktası Micro F1 olarak seçer ve gerekçesini yazar. Ölçülmüş `sonuc.json` yoktur. FPS, P95 ve RAM yazılmaz | Kartta geçerli `sonuc.json` üretmek |
| Demo videosu | BEKLIYOR | Kök README madde 5. `sablon/README.md` demo başlığı: 30–90 saniye, kesintisiz, kurgusuz, YouTube | README `Demo videosu çekilmedi` der | Çekim ve başvuru formundaki bağlantı |
| Nihai teslim | BEKLIYOR | Kök README madde 5: fork bağlantısı ve demo videosu, 20 Aralık 2026 23.59, başvuru formu | Teslim kaydı bu depoda yoktur | Form ve video. Tarih referans README'den okundu. Şartname PDF yeniden açılmadı. Çelişki olursa şartname geçerlidir |

`src/` boş değildir. `kurulum.sh` şablonda isteğe bağlıdır ve yoktur. Düzenek fotoğrafı yoktur.
