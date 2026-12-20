# Entegrasyon hazırlığı

Bu not kaptan tarafındaki mevcut hattı, ekip çıktısı gelmeden duran işi ve çıktılar geldikten sonraki bağlantıyı ayırır. Fiziksel entegrasyon yapılmadı.

## Tamamlanan kaptan işleri

- Dört mesaj sözleşmesi, sınıf eşlemesi ve sözleşme testleri
- Montaj reçetesi, durum grafiği, MCRA, Recover ve Verify
- Oturum veri denetimi
- O1 ve kenar kapıları. Kart başarısı yazılmaz
- A–D metrikleri ve resmi sonucu kapalı tutan çalıştırıcı
- Merkezi uygulama, temsilî ve üretim ayrımı, canlı operatör ekranı
- Görüntü satırını Observation şemasına çeviren uyarlama
- O1 test listesi, mimari, algoritma sınırı, lisans, uygunluk, teslim ve demo belgeleri

Bu işler kod ve belge olarak durur. Kart ölçümü, jüri `sonuc.json` dosyası ve demo videosu yoktur.

## Ekip çıktısından bağımsız hazırlık

- Üretim modu eksik model, kamera, görüntü modülü, karar motoru veya doğrulanmamış reçetede durur.
- `KararBaglanti` ve `GorselBaglanti` boşken kendi hata kodlarını verir.
- `expected.json` karar paketine ve ekrana girmez.
- `degerlendir_v13.sh` kapılar tamamlanmadan resmi sonuç bırakmaz.
- Jüri `requirements.txt` yalnız `jsonschema==4.26.0` kurar. `apt.txt` kurulacak satır içermez.
- Eski kare/daire denemesi arşivlenmez ve V1.3 kanıtı sayılmaz.

## Ekip çıktısı geldikten sonra

- Karar motoru `KararBaglanti.karar` üzerinden bağlanır. DAMA ve ADG bu bağlantının dışında yeniden yazılmaz.
- Görüntü modeli `model/` altına veya SHA256 içeren `indir.txt` satırına konur. Girdi 1×3×320×320 ve beş sınıf sırası ayrıca doğrulanır.
- Gözlem modülü `GorselBaglanti` ile uyarlamaya bağlanır. Kalibrasyon yokken `gap_mm` null kalır.
- Bağımsız sıralı oturum `test-seti/` içine, eğitim görüntüsünden ayrı konur.
- Kapılar geçince `degerlendir.sh` V1.3 çalıştırıcısını çağırır. `sonuc.json` gövdesi D deneyinin Micro F1 değeridir.
- O1 üzerinde TI ortamı açılır, pip ONNX Runtime kurulmaz, ağ kapatılarak aynı kapılar tekrarlanır.
- Demo `docs/DEMO_SCENARIO.md` sırasıyla çekilir. Ölçülmemiş sayı yazılmaz.

## Gerçek engeller

- `degerlendir.sh` ve boş sıralı `test-seti/` paylaşılır. `model/v19_best.onnx` yerelde durur; AGPL-3.0 koşulları karşılanmadığı için depoya konmaz.
- Karar motoru temsilî çağrıda `karar_uret` üretir. `hazir()` false kalır. Üretim çağrısı `karar_motoru_yok` ile durur.
- V19 ONNX yerelde durur. TIDL derlemesi yoktur. Kart CPU kaydı `docs/O1_CPU_KAYITLARI.md` içindedir ve `o1_olcumu` false kalır.
- Üretim reçetesi doğrulanmamıştır. E02 toleransı null'dur.
- Bağımsız fiziksel oturum yoktur. Micro F1, FPS, P95 ve RAM ölçülmemiştir. Yerel süre satırı `o1_olcumu: false` taşır ve kart sonucu değildir.
- Demo videosu ve başvuru formu teslim edilmemiştir.
- Ultralytics ağırlıklarının AGPL-3.0 koşulları takımın MIT metniyle çözülmemiştir.
- Eski kare/daire denemesi, O1 çalışma kayıtları ve yayımlanmayan ağırlıklar paylaşımın dışında kalır.
