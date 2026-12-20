# O1 devam raporu — 2026-12-19-1243

Kart `o1-05` açık bırakıldı. Yeniden başlatma, kapatma ve ağ kesme yapılmadı. Commit, push, merge ve yeni eğitim yapılmadı. Önceki klasörler `2026-12-18-1126`, `2026-12-19-1236` ve yedek `2026-12-19-1240-yedek` değiştirilmedi.

Bu kayıt canlı kamera testi değildir.

## Başarılı

1. Bugünkü kart kayıtları ve ortam bilgisi yedeklendi. Arşiv SHA-256 `f783b4c46207b3840dd42b469c9fd7b74c46ea4c0bddaea2cc51f7dd8e340198`. 19 dosyanın kart manifestosu ile yerel özeti eşleşti. Kanıt: `2026-12-19-1240-yedek/`, `yedek_dogrulama.json`.
2. `hazir()` kök nedeni belirlendi. `KararBaglanti.hazir()` sabit `False` döner. Import yolları ve bağımlılıklar yüklendi. Kanıt: `karar_arastirma.json`.
3. Mevcut `decision.karar` motoru kullanıldı. İkinci motor yazılmadı. Reçete verilince `karar_uret` çalıştı.
4. Kayıtlı gerçek görüntüler `source=representative` ile Observation → Decision → Recovery → Verification zincirine bağlandı. V19 ürün modeli korundu. Kanıt: `v19_zincir.json`, `zincir/v19/`.
5. V21 ayrı aday olarak kartta denendi. SHA-256 `b7e9901313a286e540539eb8ac3c16bbdcb5f52245c40d3f5cf38cb034d527ca`. V19 SHA-256 değişmedi. 40 görüntü CPU kutu F1 `0.7233`, FPS `2.52`. Kanıt: `v21_kimlik.json`, `v21_cpu/cpu.json`.
6. TIDL derleme gereksinimleri yazıldı. Çalışan ortam değiştirilmedi. Kanıt: `tidl_gereksinim.json`, `tidl_ortam.txt`.
7. SSH kesilmeden izole çevrimdışı deneme yapıldı. Kullanıcı ağ ad alanında dış bağlantı yok, yerel V19 çıkarımı çalıştı. Host ağı ve SSH sonra da açıktı. Kanıt: `cevrimdisi.json`, `cevrimdisi_host.json`, `cevrimdisi_host_sonra.json`.

## Başarısız veya kapalı kalan

1. Üretim `hazir()` hâlâ `false`. Bu, eksik import değildir; üretim kapısıdır.
2. Üretim reçetesi `UNVERIFIED`. Kayıtlı görüntü zincirinde Recovery/Verification `uretim_kapisi` ile durdu.
3. TIDL derlemesi yapılmadı. `TIDL_TOOLS_PATH` yok, `tidl_model_import` yok. Sağlayıcı adının listede olması hızlandırma değildir. `tidl_aktif` false.
4. V21 ürün modeli yapılmadı. 40 görüntü kutu F1, V19’un önceki `0.9839` değerinin altındadır. Bu kutu F1’dir, karar noktası Micro F1 değildir.

## Test edilemeyen

1. Canlı kamera: yakalama kamerası yok. `/dev/video0` ve `/dev/video1` codec düğümleridir. Durum `NOT_TESTED`.
2. E01–E04 bağımsız etiketli oturum: `test-seti/manifest.json` içinde `physical_data_collected: false` ve `sessions: []`. Kartta ve bu depoda `expected.json` yok. 301 görüntü kutu etiketidir. Micro F1 yazılmadı, `sonuc.json` üretilmedi. Neden: `bagimsiz_test_yok`. Kanıt: `e01_e04_bagimsiz.json`, `degerlendirme/sonuc.durum.json`.
3. Yazılım senaryoları E01–E04 üretti; bunlar bağımsız montaj verisi değildir ve resmi skor sayılmaz. Kanıt: `yazilim_senaryolari.json`.
4. TIDL hızlandırması ölçülmedi.
5. Kart NIC kapatılarak jüri çevrimdışı tekrarı yapılmadı. İzole ad alanı bunu yerine koymaz; yöntem SSH’yi korumak içindir.

## Karar motoru notu

Kart kapısı `KararBaglanti()` reçetesiz kurulduğu için `karar(None)` `karar_motoru_yok` verdi. Aynı kod, üretim hattında `karar_motoru is None` iken neden listesine de eklenir. `decision.karar`, `tespit`, `dama`, `adg`, recover ve verify kartta import edildi. `decision_engine.py` dosyası yoktur; mevcut motor `src/decision/` altındadır.
