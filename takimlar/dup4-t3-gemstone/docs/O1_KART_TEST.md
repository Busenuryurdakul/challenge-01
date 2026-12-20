# O1 fiziksel kart testi

Bu belge yarın kartta izlenecek sırayı tek yerde toplar. Komutların burada durması kart başarısı, FPS, TIDL hızlandırması, fiziksel montaj veya yarışma skoru değildir. Ölçülmeyen sayı yazılmaz.

Referans ortam T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) ve `t3-gem-o1-edgeai` 11.0'dır. Kart AM67A tabanlıdır. Erişim yöntemi resmî imaj belgesindeki yoldur. Bu depoda adres veya parola yoktur.

Ürün modeli V19'dur. V20 O1 adaydır. V21 arşivdir. Ağırlıklar AGPL-3.0 dağıtımı kapanmadan depoya konmaz. Kartta ağırlık ayrıca ve lisans kararıyla taşınır.

Paket doğrulaması yayımlanmamış `o1-aktarim` klasörüne ve bu bilgisayardaki kullanıcı yoluna bakmaz. Model dosyası yoksa doğrulama `model_yok` yazar. Eksik dosya varmış gibi gösterilmez.

## 0. Kart öncesi yerel kontrol

Takım klasöründen, geliştirme makinesinde:

```bash
py -3 o1-uctan-uca/dogrula.py
py -3 o1-v20-aday/dogrula.py
```

Beklenen ortak satırlar: paket adı `dogrulandi`, `agirlik_yok`, `uretim_kapisi_kapali`.

Model yokken beklenen satır `model_yok` olur. Bu, paketin bozuk olduğu anlamına gelmez. Ağırlık paketin içindeyse doğrulama `agirlik_var` ile durur.

Temiz kopyada `o1-aktarim` yoktur. Doğrulama bu klasörü aramaz.

## 1. Kart kurulumu

Sıra bozulmaz.

1. Minimal imaj eMMC'ye yazılır.
2. `sudo apt install t3-gem-o1-edgeai git`
3. `/boot/uEnv.txt` içindeki `overlays=` satırına `k3-am67a-t3-gem-o1-edgeai-apps.dtbo` eklenir ve kart yeniden başlar.
4. Ortam açılır: `source /opt/t3-edgeai-env`

Karttaki TI ONNX Runtime üzerine pip `onnxruntime` kurulmaz. `requirements.txt` yalnız `jsonschema==4.26.0` kurar; `apt.txt` kurulacak satır içermez.

## 2. Kart kimliği ve kaynak

Oturum açılmadan önce yazılır. Bu kayıt çıkarım ölçümü değildir.

```bash
uname -m
nproc
free -h
```

Beklenen makine `aarch64` olur. `nproc` ve `free` not edilir. FPS ve P95 bu adımda boş kalır.

Takım klasöründen ortam izi:

```bash
python3 -c "import json,sys; sys.path.insert(0,'src'); from edge.init import sistemi_hazirla; print(json.dumps(sistemi_hazirla(), ensure_ascii=False))"
```

`o1_uzerinde` true olması için ortam dosyası, overlay, Ubuntu 22.04 kaydı ve `aarch64` birlikte gerekir. `tidl_dogrulandi` false kalır. `tidl_hizlandirma` `NOT_TESTED` kalır.

## 3. Paket doğrulaması kartta

Önce ürün ağacı, sonra aday paket. Model henüz kopyalanmamışken çalıştırılır.

```bash
python3 o1-uctan-uca/dogrula.py
python3 o1-v20-aday/dogrula.py
```

Beklenen: her iki paket `dogrulandi`, `agirlik_yok`, `model_yok`, `uretim_kapisi_kapali`.

Eksik kaynak dosyası varsa doğrulama `eksik:` ile durur. Manifest uyuşmazsa `manifest:` ile durur. Bu kontroller kapatılmaz.

## 4. Model yok kapısı

Ağırlık kopyalanmadan önce, takım klasöründen:

```bash
python3 -c "import sys; sys.path.insert(0,'src'); from edge.init import ayar_yukle, ErisimHatasi; from edge.inference import model_denetimi, cikarim_iste; print(model_denetimi(ayar_yukle()));
try:
    print(cikarim_iste(ayar_yukle()['model'].get('path'), True))
except ErisimHatasi as exc:
    print(exc.kod)"
```

Dosya yokken beklenen sonuç `MODEL_YOK` ve `model_yok` kodudur. Kapı dosyayı varmış gibi göstermez.

## 5. Ağırlığın karta alınması

Lisans kararı yoksa bu adım atlanır ve sonraki çıkarım adımları `model_yok` ile kalır.

Lisans kararı varsa:

- Ürün yolu: `model/v19_best.onnx`
- Aday yol: `training/v20-aday/cikti/v20_aday_best.onnx` veya aday paket içinde `model/v20_aday_best.onnx`

Kopyadan sonra SHA-256 yerel kayıtla karşılaştırılır. Özet uyuşmazsa çıkarım başlatılmaz.

Ürün özeti:

- `v19_best.onnx` `a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d`

Aday özeti:

- `v20_aday_best.onnx` `97137f40772eba10a0dff8def306157e2f6db0f6ef2bfb2404e3110e76d8d275`

Girdi `1×3×320×320`. Sınıf sırası mil, rulman, pul, segman, kapak. `configs/edge_config.json` içindeki `present` alanı kendiliğinden true yapılmaz.

Kopyadan sonra iki kapı ayrı okunur.

Takım ürün kapısı `model/v19_best.onnx` yoluna bakar. Dosya yokken `model_yok` kalır. Dosya varken kapı dosyayı okuyabilir; `cikarim_iste` yine oturum çalıştırmaz.

Paket doğrulaması paket içi göreli yola bakar. `o1-uctan-uca` için yol `o1-uctan-uca/model/v19_best.onnx` olur. `o1-v20-aday` için yol paket içindeki `model/v20_aday_best.onnx` veya takım ağacındaki `training/v20-aday/cikti/v20_aday_best.onnx` olur. Paket klasörüne ağırlık konursa doğrulama `agirlik_var` ile durur. Paket dışında, bakılan göreli yolda dosya varsa `model_var` yazılabilir. `model_var` çıkarım yapıldığı anlamına gelmez.

## 6. Kamera kapısı

Kamera bağlanmadan akış açılmaz. USB veya MIPI düğümü seçilmeden boru hattı yazılmaz.

```bash
python3 -c "import sys; sys.path.insert(0,'src'); from edge.init import ayar_yukle, ErisimHatasi; from edge.camera import kamera_durumu, akis_ac; print(kamera_durumu(ayar_yukle()));
try:
    akis_ac(ayar_yukle())
except ErisimHatasi as exc:
    print(exc.kod)"
```

Kamera yokken beklenen kayıt `durum=NOT_TESTED`, `gstreamer_acildi` false ve kod `kamera_acilmadi` şeklindedir.

## 7. Karar ve üretim kapısı

```bash
python3 -c "import sys; sys.path.insert(0,'src'); from core.pipeline import KararBaglanti; from core.init import UygulamaHatasi
try:
    KararBaglanti().karar(None)
except UygulamaHatasi as exc:
    print(exc.kod)"
```

Beklenen kod `karar_motoru_yok` şeklindedir. `KararBaglanti.hazir()` false kalır. Üretim reçetesi `UNVERIFIED` kalır. `production_plan_allowed` false kalır. `tolerance_mm` null kalır. `calibration` null kalır. `gap_mm` null kalır.

YOLO kutusunun yokluğu tek başına boş yuva kanıtı değildir. Üretim zinciri E01–E04 yazmaz.

## 8. CPU çıkarımı

TIDL bu adımda açılmaz. Model kapısı `model_yok` vermeden CPU denemesi başlatılmaz.

Sağlayıcı listesi:

```bash
python3 -c "import onnxruntime as ort; print(ort.get_available_providers())"
```

CPU denemesi `CPUExecutionProvider` ile yapılır. Aday ayarı `configs/v20_aday.json` olur. Ürün ayarı `configs/vision.json` olarak kalır.

Ölçülen FPS, ortalama gecikme, P95 ve RAM ayrı karta yazılır. Bu belge sayı taşımaz. Önceki yerel CPU kaydı kart ölçümü değildir.

## 9. TIDL

CPU adımları bitmeden TIDL derlemesi başlatılmaz.

1. Sağlayıcı listesinde `TIDLExecutionProvider` yoksa derleme başlatılmaz.
2. `TIDL_TOOLS_PATH` yoksa derleme başlatılmaz.
3. Model dosyası yoksa derleme başlatılmaz.
4. Derleme `src/vision/runtime.py` içindeki kapıdan geçer.
5. TIDL çıkarımı ayrı oturumdur. CPU süresi TIDL süresi yerine yazılmaz.
6. Sağlayıcı adının listede görünmesi hızlandırma ölçümü değildir. `tidl_dogrulandi` false kalır.

## 10. Çevrimdışı tekrar

Ağ kablosu ve kablosuz bağlantı kapatılır. `pip` ve `apt` çalıştırılmaz. Ortam kaydı, model kapısı ve kamera kapısı tekrarlanır. Çıktı, ağ açıkken alınan kapı değerleriyle aynı olmalıdır.

## 11. Değerlendirme kapısı

```bash
python3 src/evaluation/calistir_v13.py --test-seti test-seti --cikti cikti-o1
```

Bağımsız sıralı oturum yokken `sonuc.json` yazılmaz. Beklenen neden `bagimsiz_test_yok` olur. Kutu F1, karar noktası Micro F1 yerine yazılmaz.

Jüri komutu repo kökündendir ve bu kart hazırlığında değiştirilmez:

```bash
sudo python3 olcum/calistir.py --takim dup4-t3-gemstone
```

## Kartta işaretlenecek liste

Her satır kartta evet olmadan boş kalır. Bu makinede hiçbiri işaretlenmedi.

- [ ] Minimal imaj eMMC'de
- [ ] `t3-gem-o1-edgeai` kurulu ve overlay yeniden başlatıldı
- [ ] `/opt/t3-edgeai-env` açıldı
- [ ] `uname -m` çıktısı `aarch64`
- [ ] `sistemi_hazirla()` kaydı saklandı
- [ ] `o1-uctan-uca/dogrula.py` geçti
- [ ] `o1-v20-aday/dogrula.py` geçti
- [ ] Model yokken paket doğrulaması `model_yok` yazdı
- [ ] Model yokken kenar kapısı `model_yok` verdi
- [ ] Sağlayıcı listesi saklandı; hızlandırma hâlâ `NOT_TESTED`
- [ ] Kamera düğümü seçildi ve resmî boru hattı ayrıca yazıldı
- [ ] V19 ONNX kartta, özet eşleşti, girdi 1×3×320×320
- [ ] V20 aday ONNX ayrıca alındıysa özet eşleşti; ürün modeli değişmedi
- [ ] Beş sınıf sırası mil, rulman, pul, segman, kapak
- [ ] Karar kapısı reçetesizken `karar_motoru_yok` verdi
- [ ] `hazir()` false kaldı
- [ ] CPU denemesi TIDL'den önce yapıldı
- [ ] TIDL, CPU bitmeden başlatılmadı
- [ ] Ağ kapalıyken aynı kapılar tekrarlandı
- [ ] `free` ve `nproc` notu alındı; FPS ve P95 yalnız ölçüldüyse yazıldı
- [ ] Kalibrasyon `validated` değil; `gap_mm` null
- [ ] `tidl_dogrulandi` false
- [ ] Bağımsız montaj oturumu yokken `sonuc.json` yazılmadı
