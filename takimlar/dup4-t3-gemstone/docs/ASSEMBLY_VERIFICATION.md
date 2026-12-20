# Montaj doğrulama hazırlığı

Bu not yazılım bağlantılarını ve sentetik senaryoları ayırır. Fiziksel test sonucu, ölçülmüş tolerans ve yarışma skoru yoktur. V19 ağırlığı değiştirilmedi. Model lisansı organizasyonun yazılı görüşüne kadar açıktır.

## Bağlantılar

| Adım | Durum |
| --- | --- |
| YOLO `runtime.detect` | Yerel `model/v19_best.onnx` ile kutu üretir. Eşik ve NMS değişmedi. |
| `runtime.observe` | `configs/vision.json` boyutu 320×320 ister. Operatör görünürlüğü yoksa satır `UNKNOWN` kalır. `gap_mm` null kalır. |
| `V19Gozlem` | `detect` ve `observe` satırını yuvaya bağlar. Üretim `ac()` bu modülü kendiliğinden takmaz. |
| `GorselBaglanti` | Modül yoksa `gorsel_modul_yok`. Modül verilince `adapter.uyarla` Observation 1.3.0 üretir. |
| DAMA | `karar_uret` oturum hafızasını işler. Aynı karar noktası tekrarında içerik değişmez. |
| ADG | Yalnız `verification.status = VERIFIED` ve ilgili bayrak true iken kenar ve beklenen parça üretir. Üretim reçetesinde grafik boştur. |
| Decision | `KararBaglanti.karar` reçete verilince `karar_uret` çağırır. `hazir()` false kalır. |
| MCRA / Recover | Decision ve reçeteden plan arar. Üretim kapısı kapalıyken `uretim_kapisi` döner. `PLAN_FOUND` uygulanmış düzeltme değildir. |
| Verify | Yeni gözlem yoksa `kanit_bekleniyor` veya `plan_yok`. Şema `SUCCESS` gerçek montaj başarısı sayılmaz. |
| Operatör ekranı | `ui_feed` kayıt dosyasını okur. `cikarim_yapildi` false kalır. |

Üretim `isle()` bu makinede durur. Ölçülen nedenler: `recete_dogrulanmadi`, `kamera_yok`, `gorsel_modul_yok`, `karar_motoru_yok`. Yerel ONNX okunabildiği için `model_yok` bu kayıtta yoktur. Observation ve Decision üretilmez.

`src/decision/tespit.py` içindeki `parca_kaniti` görünürlük, kutu ve montaj durumunu ayırır. `UNKNOWN` veya `OCCLUDED` görünürlük `FULL` ya da `MISSING` olmaz. `VISIBLE` ve geçerli kutu görsel varlıktır. YOLO kutusunun yokluğu tek başına boş yuva kanıtı değildir. `VISIBLE` satır ancak ayrı `occupancy=EMPTY` kanıtıyla boş yuva olarak kalır. Aksi halde satır `UNKNOWN` kalır. E01 `yok` ister. E03 sonraki parçanın `var` ve öncülün `yok` olmasını ister. E04 `var` veya `yok` ister. Üretim reçetesi `UNVERIFIED` olduğu için üretim zinciri E01–E04 yazmaz. E02, ölçülmüş tolerans, `MEASURED` geometri, görünür rulman ve sayısal `gap_mm` birlikte varsa yazılabilir. Üretim reçetesinde tolerans null ve durum `UNMEASURED` olduğu için E02 de yazılmaz.

320×320 olmayan karede `detect` letterbox yapar. `observe` ROI’yi kaynak çözünürlüğe ölçekler. `kutu-test-seti` içinde 280 görüntü 320×320, 21 görüntü başka boyuttadır.

## E01–E04 sentetik senaryolar

Bu senaryolar `tests/test_assembly_scenarios.py` içindedir. Reçete kopyası bellekte durur. Diske üretim reçetesi yazılmaz. Sonuç fiziksel test ve yarışma skoru değildir.

| Kod | Sentetik girdi | Bugünkü motor çıktısı |
| --- | --- | --- |
| E01 | Doğrulanmış sıra `washer_1`. Pul kutusu yok, görünürlük `VISIBLE`, doluluk `EMPTY`. | Temsilî reçetede E01 yazılır. Doluluk kanıtı yoksa pul `UNKNOWN` kalır. Örtülü pul E01 değildir. |
| E02 | Bellekte `tolerance_mm = 0.5`, `comparator = lte`, `gap_mm = 0.8`. | E02 yazılır. `gap_mm = 0.4` iken yazılmaz. Üretim reçetesinde yazılmaz. 0,5 mm ölçülmüş limit değildir. |
| E03 | Doğrulanmış bağımlılık: pul, rulmana bağlı. Rulman boş yuva kanıtı, pul kutusu var. | Temsilî reçetede E03 yazılır. Kanıt yetersizse durum `UNKNOWN` kalır. |
| E04 | Doğrulanmış kapatma: kapak için mil `FULL`. `CLOSE` olayı, mil boş yuva kanıtı. | Temsilî reçetede E04 yazılır. Üretim reçetesinde risk `UNVERIFIED` kalır. |

Mevcut `tests/test_decision.py` ve `tests/test_decision_integration.py` aynı sentetik ayrımı korur. Temsilî fikstür `tests/fixtures/assembly_recipe_mock.json` fiziksel doğrulama değildir.

## Sentetik kayıt ve fiziksel test

`kutu-test-seti/` 301 görüntülük kutu ölçümüdür. `test-seti/` sıralı montaj oturumu içindir. `manifest.json` şu an `physical_data_collected: false` ve boş oturum listesi taşır. Sentetik kare bu klasöre gerçek montaj verisi olarak konmaz.

Kayıt altyapısı `src/evaluation/oturum_kayit.py` içindedir. `session_XXX/frames` ve `observations` açılır. Observation yazılır. `expected.json` çıkarım klasörüne yazılmaz. Manifest fiziksel veri bayrağını bu modül true yapmaz. `beklenen_taslak` karar noktası ve hata kodu taşımaz. Fiziksel kare gelmeden `expected.json` doldurulmaz.

## A–D çalıştırılabilirlik

`deneyleri_karsilastir` hazır tahmin kayıtlarını puanlar. Model çağırmaz. A yalnız E01, B E01 ve E02, C ve D E01–E04 kabul eder.

Canlı `calistir` bağımsız oturum, çalışan model, doğrulanmış üretim reçetesi, hazır karar motoru ve tahmin ister. Bugünkü `test-seti` için çıkış 1 ve neden `bagimsiz_test_yok` olur. `sonuc.json` yazılmaz. A ve B için ayrı canlı üretici bağlı değildir. D Micro F1 ölçülmedi.

## Operatör ekranı

Canlı sunucu `127.0.0.1:8765` kayıt yokken “Canlı kayıt klasöründe mesaj yok” gösterir. Karar, kutu ve FPS uydurulmaz.

Algoritma kaydı ayrı bir yerel kayıtta okutuldu. YOLO → Observation → üretim reçetesi kararı boş kod ve `UNVERIFIED` üretti. Sentetik E02 kaydında ekran beslmesi `error_codes = ["E02"]` ve `risk = FAULTY` okudu. Recovery nedeni `unknown_hedef` kaldı; plan mesajı yoktu. Ekran kodu Decision kaydından alır. `PLAN_FOUND` uygulanmış düzeltme olarak yazılmaz. Arayüz kodu değiştirilmedi.

## Fiziksel reçete için gereken ölçümler

`configs/assembly_recipe.json` doğrulanmadan önce sahada ölçülmesi gerekenler:

- Montaj sırası ve `sequence.part_ids`
- Parçalar arası bağımlılık kenarları
- Fiziksel erişim kısıtı: hangi parça hangi bölgeyi kapatır
- Sökme ve takma ön koşulları ile durum geçişleri
- Rulman `gap_mm` limiti, birimi ve karşılaştırıcı (`lte`, `gte` veya `eq`)
- Kalibrasyon: `validated`, şerit, `mm_per_px`, kare boyutu
- Kapatma ön koşulları: `CLOSE` için gerekli parça durumları
- Altı doğrulama bayrağının gerçek ölçümle true olması
- `verification.status = VERIFIED` ve üretim planı izni

Bu listede sayısal tolerans yoktur. Temsilî 0,5 mm değeri yazılım senaryosudur.

## O1 nihai test paketi

Pakette bulunması gerekenler yerelde durur: `degerlendir.sh`, `src/evaluation/calistir_v13.py`, görüntü ve karar modülleri, MCRA, Recover, Verify, `configs/`, `test-seti/manifest.json`, `kutu-test-seti/`, `jsonschema==4.26.0` içeren `requirements.txt`, boş `apt.txt`, `edge/o1_probe.py`.

`configs/edge_config.json` içinde `model.path` `model/v19_best.onnx` yazar. `present` false kalır. Ağırlık AGPL-3.0 dağıtımı kapanmadığı için depoya konmaz. `hazir()` false kalır. TIDL derlemesi ve kart kamerası bu hazırlıkta çalıştırılmadı. `docs/O1_CPU_KAYITLARI.md` önceki CPU kaydını okur. `o1_olcumu` false kalır. Bu kayıt TIDL veya jüri skoru değildir.

Ayrıntılı görüntü kaynağı `docs/TEST_IMAGE_SOURCE_INVENTORY.md` içindedir.
