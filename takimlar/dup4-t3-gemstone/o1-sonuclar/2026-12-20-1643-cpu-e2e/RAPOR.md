# 20 Aralık 2026, 16:43–17:00: CPU uçtan uca, Verify, E01 kanıt zinciri

Commit, push ve merge yapılmadı. Ürün modeli V19 (`a83b130f…`) değişmedi. Üretim reçetesi UNVERIFIED kaldı.

## 1. CPU yolu (ürün yolu)

| Ortam | Kod | Sonuç |
|---|---|---|
| PC (Python 3.14, ort 1.32.0) | çalışma ağacı, `feature/full-integration` + yerel değişiklikler | `pytest tests`: 195/195 geçti |
| PC | `calistir_v13.py --test-seti test-seti` | çıkış 1, `bagimsiz_test_yok`, `sonuc.json` yazılmadı (bağımsız set boş, beklenen) |
| PC, aday sunucu 8778 (V20 aday, temsilî) | `senaryo_t104.py` | 24 karede karar kodları önceki koşuyla aynı; Verify değişti (bkz. 3) |
| Kart o1-02, 16:52 (ort 1.15.0, cv2 4.5.4) | dar paket `kart_cpu_e2e_kod.tar.gz` (`f38260a0…`) | testler 174 geçti / 14 kaldı / 2 içe aktarılamadı |
| Kart o1-02 | `degerlendir.sh` | çıkış 1, `bagimsiz_test_yok`, `sonuc.json` yok |
| Kart o1-02 | V19 CPU temsilî oturum (3 kare) | sağlayıcı yalnız `CPUExecutionProvider`; T01 E01+E03 (insan doğrulamalı boş yuva), T02 ve T03 kod yok |

Kart test hatalarının 16'sı da dar pakette olmayan dosyalardan kaynaklanıyor: `kutu-test-seti`, `ui/`, `model/README.md`, `requirements-vision.txt`, `edge/o1_probe.py`, `scripts/`. `test_edge` iki testi PC'de çalışmak için yazılmış (`o1_iz` beklentisi). Tam paket (`kart_cpu_e2e_kod_tam.tar.gz`, `5f650296…`) hazırlandı. Ancak rezervasyon 16:54'te bittiği için kartta çalıştırılamadı. Kart sonuç arşivi: `kart/o1-cpu-e2e-2026-12-20-1647.sonuc.tar.gz` (`4c108afd…`).

V19 oturum süreleri yalnız 3 karedir ve metrik değildir. İlk nokta model yüklemesini içerir: 4992 ms, ardından 505 ms ve 516 ms.

### 1a. Kart o1-05, 17:12–17:35 (tam paket)

Bağlantı kesildikten sonra açılan kart farklı bir kart: o1-05, temiz kurulum, ev klasörü boş. o1-02'deki dosyalar bu kartta yok; o1-02 logları PC'de `kart/` altında korunuyor. Kartta TIDL, remoteproc, IPC veya reboot işlemi yapılmadı; iki C7x çekirdeği açılışta `running` durumundaydı ve D durumunda süreç yoktu.

Kurulum (`kart_kurulum.sh`, kayıt `kart-o1-05-1722/kurulum_*.txt`, `apt_*.log`, `pip.log`): `apt-get install t3-gem-o1-edgeai` ve `pip install --user jsonschema`. onnxruntime pip ile kurulmadı. Ortam o1-02 ile aynı: ort 1.15.0, cv2 4.5.4, numpy 1.26.4, jsonschema 4.26.0. V19 sha `a83b130f…` eşleşti, 40 görüntü yerinde.

| Adım | Sonuç |
|---|---|
| Testler, tam paket `kart_cpu_e2e_kod_tam.tar.gz` (`5f650296…`) | 188 geçti / 3 kaldı / 1 içe aktarılamadı |
| `edge.healthcheck.denetle` (`healthcheck-1735/`) | çıkış 0: O1 izleri tam, model okundu (1×3×320×320 → 1×9×2100), TIDL sağlayıcı listelendi, `tidl_hizlandirma` NOT_TESTED |
| `degerlendir.sh` | çıkış 1, `bagimsiz_test_yok`, `sonuc.json` yok (beklenen) |
| V19 CPU temsilî oturum | yalnız `CPUExecutionProvider`; D = T01 [E01, E03], T02 [], T03 []; E01 kanıtı `insan_dogrulamali_bos_yuva` (T01); T02'deki işaretsiz doluluk kullanılmadı |

Kalan 4 sorun karar, MCRA veya Verify kaynaklı değil:

- `test_dataset` ve `test_v19::test_windows_etiket_yolu`: `training/dataset/split_dataset.py` ve `training/v19/kutu.py` pakette yok. `paket_yap.py`, `training/` klasörünü ağırlıklar yüzünden dışarıda bırakıyor.
- `test_edge::test_bu_makine_cikarim_yazmaz` ve `test_o1_probe::test_bu_makine_kart_degildir`: bu testler makinenin O1 olmadığını varsayıyor. Kartta `o1_uzerinde` true döndüğü için kalıyorlar; davranış doğru.

İlk koşudaki `healthcheck=1`, `kart_cpu_e2e.sh` içindeki yanlış fonksiyon adından (`sistemi_hazirla`) kaynaklandı. Betik `denetle` olarak düzeltildi ve kontrol ayrı klasörde yeniden koşuldu.

V19 oturum süreleri (3 kare, metrik değil): 4841 ms (model yükleme dahil), 498 ms, 485 ms. Sonuç arşivi `kart-o1-05-1722/o1-cpu-e2e-2026-12-20-1722.sonuc.tar.gz` (`b0a232de…`).

## 2. TIDL yolu

Doğrulanmadı. `tidl_aktif` false. Bu oturumda karta TIDL, remoteproc, IPC veya reboot işlemi yapılmadı. o1-05 temiz açıldı ve plan uygulanabilir durumdaydı. Kullanıcı kararıyla TIDL'e dokunulmadı; teslim CPU yolunda. Ayrıntı ve sonraki adımlar `TIDL_YENIDEN_BASLATMA_SONRASI_PLAN.md` içinde. Takım modeli için TIDL F1, gecikme ya da FPS değeri yoktur. Zoo modelinin 10.17 ms sonucu takım sonucu sayılmaz.

## 3. Verify düzeltmesi

Hata `src/recovery/verify.py` içindeki `_e03_neden` fonksiyonundaydı. Plan adımı `REMOVE cover_1` ile eşleşen karede pul görünür olduğu için bu kare "pul söküldü" olarak okunuyordu. Bunun sonucu:

- `basarili_duzeltme` RECHECK: önce UNVERIFIED `bagimlilik_sirasi`, şimdi SUCCESS (`basari`).
- `basarisiz_duzeltme` RECHECK: önce UNVERIFIED `bagimlilik_sirasi`, şimdi FAILED (`hata_suruyor`).

Düzeltmede plan adımıyla eşleşen REMOVE karesi o adımın parçasına atanıyor. Plan dışı REMOVE karesi eskisi gibi `bagimlilik_sirasi` veriyor. `tests/test_verify.py::test_plan_sokmesi_oncul_sokmesi_sayilmaz` üç durumu da kapsıyor. Verify, Micro F1'e girmediği için `metrik_t104` (0.5333) değişmiyor.

## 4. E01 yuva doluluk kanıt zinciri

Jüri zinciri (`calistir_v13.py` → `oturum_cikarim.py` → `V19Gozlem` → `yuva_kaniti` → karar):

- Kutusuz yuva ancak `occupancy = EMPTY` ise VISIBLE kalır. Aksi halde UNKNOWN olur ve E01 yazılmaz.
- Doluluk artık yalnız `"occupancy_source": "human"` işaretli karar noktasında kullanılır. İşaretsiz veya otomatik doluluk yok sayılır. Böylece eksik ya da otomatik kanıttan E01 üretilmez.
- `rapor.json` içinde `e01_kanit` alanı her doluluk kaydını (`kullanildi`) ve her D deneyi E01 bulgusunu (`insan_dogrulamali_bos_yuva` veya `insan_kaniti_yok`) listeler.
- Testler: `tests/test_e01_kanit_kaynagi.py` (insan, işaretsiz, otomatik ve doluluksuz durumlar). Belge: `docs/DATA_COLLECTION.md`.

`t104` senaryolarındaki (aday sunucu) E01'ler `aday/yuva_otomatik.py` adlı otomatik adaydan gelir; insan doğrulamalı değildir. Kaçırılan `eksik_pul` ve `erken_kapatma` noktaları kanıt boşluğudur (yuva UNKNOWN); E01'e zorlanmadı. `yanlis_sira` senaryosu `eksik_pul` ile aynı kareleri kullanır. Bu bir senaryo tasarım hatasıdır; ayrı bir sıra hatası ölçmez.

## 5. Teslim dalı ile ayrışma

`origin/teslim/final` (833ffa6, "supersede feature/full-integration") bu çalışma ağacından büyük ölçüde farklı: 114 dosya, yaklaşık 13 bin satır. Orada:

- `degerlendir.sh`, `src/degerlendir.py` ile V19 kutu tespitini ölçer.
- `verify.py` aynı noktada farklı bir düzeltme taşır (`not _kutulu`).
- Boş yuva kanıtı otomatik üretilir: `src/vision/yuva.py` profil, halka ve referans kare farkı kullanır. Belirsiz durum UNKNOWN kalır. Bu kanıt insan doğrulamalı olarak işaretlenmez.

Bu rapordaki değişiklikler teslim dalına aktarılmadı. `verify_duzeltme.patch` teslim dalına uygulanmaz (`git apply --check` başarısız; dal zaten farklı bir düzeltme taşıyor).
