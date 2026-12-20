# O1 test hazırlığı

Bu liste kartta yapılacak işi ayırır. Bu makinede yeni kart oturumu yoktur. Aşağıdaki komutlar kayıt üretir; geçmeleri donanım, kamera, ONNX veya TIDL başarısı değildir. Kart günü sırası `docs/O1_KART_TEST.md` içindedir.

Referans ortam T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) ve `t3-gem-o1-edgeai` 11.0'dır. Kart AM67A tabanlıdır. Çıkarım, kurulum bittikten sonra internetsiz ve yalnız O1 üzerinde yapılır. `requirements.txt` yalnız `jsonschema==4.26.0` kurar; `apt.txt` kurulacak satır içermez. Karttaki TI ONNX Runtime üzerine pip paketi kurulmaz.

Önceki CPU kaydı `docs/O1_CPU_KAYITLARI.md` içindedir. O kayıt `o1_olcumu` false ve `tidl_aktif` false bırakır. TIDL sonucu yazılmaz.

## Karta giden paket

Takım klasörünün izlenen ağacı kopyalanır. Ağırlık dosyası AGPL-3.0 dağıtımı kapanmadan pakete konmaz. Yerel ürün yolu `model/v19_best.onnx` olur. `configs/edge_config.json` bu yolu yazar; `present` false kalır. `indir.txt` yoktur.

| Dahil | Görevi |
| --- | --- |
| `src/` | Uygulama, kenar kapıları, V19 gözlem köprüsü, karar yardımcıları, kurtarma, değerlendirme |
| `configs/` | 320×320 beyanı, sınıf sırası, doğrulanmamış reçete |
| `src/vision/v19_gozlem.py` | YOLO satırını Observation'a bağlar. Üretim kapısını açmaz |
| `src/decision/` | DAMA, ADG ve E01–E04. `KararBaglanti.hazir()` false kalır |
| `src/recovery/` | MCRA, Recover, Verify |
| `src/evaluation/` | V1.3 çalıştırıcı ve oturum kayıt altyapısı |
| `edge/o1_probe.py` | Dosya izi. `tidl_dogrulandi` false kalır |
| `docs/O1.md`, `docs/hardware_setup.md`, `docs/EDGE_INTEGRATION.md`, `docs/O1_CPU_KAYITLARI.md`, bu dosya | Kart adımları |
| `tests/test_o1_probe.py`, `tests/test_edge.py`, `tests/test_assembly_scenarios.py` | Kapıların bu makinedeki denetimi |
| `requirements.txt`, `apt.txt` | `jsonschema==4.26.0`; apt boş. Jüri bu dosyaları kullanır |
| `kutu-test-seti/` | 301 görüntülük kutu ölçümü. Paylaşım izni doğrulanmadı |
| `test-seti/` | Sıralı montaj yeri. Fiziksel oturum yok |

Pakete konmaz: yayımlanmamış `.pt` / `.onnx` ağırlık, sentetik eğitim arşivi, `requirements-vision.txt` kurulumu, eski kare/daire denemesi, ölçülmemiş FPS, P95 veya RAM. Resmî `olcum/`, dondurulmuş şemalar ve `degerlendir.sh` bu hazırlıkta değiştirilmez.

`degerlendir.sh` `src/evaluation/calistir_v13.py` çağırır. Bağımsız oturum yokken `sonuc.json` yazılmaz. Bugünkü neden `bagimsiz_test_yok` olur.

## Kartta bağlantı ve ortam

Kartın başında, erişim yöntemi resmî imaj belgesindeki yoldur. Bu depoda adres veya parola yoktur.

1. Minimal imaj eMMC'ye yazılır.
2. `sudo apt install t3-gem-o1-edgeai git`
3. `/boot/uEnv.txt` içindeki `overlays=` satırına `k3-am67a-t3-gem-o1-edgeai-apps.dtbo` eklenir ve kart yeniden başlar.
4. Ortam açılır: `source /opt/t3-edgeai-env`

Takım klasöründen kayıt:

```bash
python3 -c "import json,sys; sys.path.insert(0,'src'); from edge.init import sistemi_hazirla; print(json.dumps(sistemi_hazirla(), ensure_ascii=False))"
```

`o1_uzerinde` true olması için canlı Linux kökünde ortam dosyası, overlay, Ubuntu 22.04 kaydı ve `aarch64` birlikte gerekir. Bu dört iz kart doğrulamasının tamamı değildir. `tidl_dogrulandi` bu kayıtta false kalır. Sağlayıcı adı listede görünse de `tidl_hizlandirma` `NOT_TESTED` kalır.

Sağlayıcı listesi, TI ortamı açıldıktan sonra ayrıca okunur:

```bash
python3 -c "import onnxruntime as ort; print(ort.get_available_providers())"
```

Bu satır hızlandırma ölçümü değildir. Liste boşsa veya `TIDLExecutionProvider` yoksa derleme başlatılmaz.

## Kamera, ONNX ve TIDL

Kamera kapısı akış açmaz:

```bash
python3 -c "import sys; sys.path.insert(0,'src'); from edge.init import ayar_yukle, ErisimHatasi; from edge.camera import kamera_durumu, akis_ac; print(kamera_durumu(ayar_yukle()));
try:
    akis_ac(ayar_yukle())
except ErisimHatasi as exc:
    print(exc.kod)"
```

Beklenen kayıt `durum=NOT_TESTED`, `gstreamer_acildi` false ve kod `kamera_acilmadi` şeklindedir. Resmî belge bu depoya belirli bir GStreamer boru hattı koymadığı için boru metni üretilmez. USB veya MIPI düğümü kartta seçilmeden akış açılmaz.

Model kapısı dosya yokken oturum açmaz:

```bash
python3 -c "import sys; sys.path.insert(0,'src'); from edge.init import ayar_yukle, ErisimHatasi; from edge.inference import model_denetimi, cikarim_iste; print(model_denetimi(ayar_yukle()));
try:
    print(cikarim_iste(ayar_yukle()['model'].get('path'), True))
except ErisimHatasi as exc:
    print(exc.kod)"
```

Dosya yokken beklenen sonuç `MODEL_YOK` ve `model_yok` kodudur. Yerel dosya duruyorsa kapı dosyayı okuyabilir. `cikarim_iste` yine oturum çalıştırmaz; neden `oturum_calistirilmadi` olur. Kart sınaması `src/edge/inference.py` kapısından geçer. `V19Gozlem` üretim `ac()` içine kendiliğinden bağlanmaz.

TIDL derlemesi model dosyası, `TIDL_TOOLS_PATH` ve sağlayıcı listesi tamamlanmadan başlatılmaz. Derleme bu listede yoktur.

## Çevrimdışı çalışma ve kaynak

Ağ kablosu ve kablosuz bağlantı kapatılır. `pip` ve `apt` çalıştırılmaz. Ardından ortam kaydı ve iki kapı komutu tekrarlanır. Çıktı, ağ açıkken alınan kayıtla aynı kapı değerlerini taşımalıdır.

Kaynak notu çıkarım ölçümü değildir. Kartta, oturum açılmadan önce yazılır:

```bash
uname -m
nproc
free -h
```

`healthcheck` kaydındaki `metrik` null kalır. FPS, P95 ve RAM ancak ileride gerçek bir oturum kartta çalışınca ayrı bir ölçüm notuna yazılır. Bu dosya o sayıları taşımaz.

## Karar motoru ve üretim kapısı

Karar paketi depoda durur. `KararBaglanti.hazir()` false kalır. Reçete verilmeden `karar` `karar_motoru_yok` üretir. Üretim hattı doğrulanmış reçete, kamera, görüntü modülü veya karar motoru eksikse durur. Observation ve Decision üretilmez.

```bash
python3 -c "import sys; sys.path.insert(0,'src'); from core.pipeline import KararBaglanti; from core.init import UygulamaHatasi
try:
    KararBaglanti().karar(None)
except UygulamaHatasi as exc:
    print(exc.kod)"
```

Beklenen kod `karar_motoru_yok` şeklindedir. Üretim reçetesi `UNVERIFIED` kaldığı için üretim zinciri E01–E04 yazmaz. YOLO kutu yokluğu tek başına boş yuva kanıtı değildir. Bu hazırlık karar motorunu değiştirmez.

## Kartta işaretlenecek liste

Her satır kartta evet olmadan boş kalır.

- [ ] Minimal imaj eMMC'de
- [ ] `t3-gem-o1-edgeai` kurulu ve overlay yeniden başlatıldı
- [ ] `/opt/t3-edgeai-env` açıldı
- [ ] `uname -m` çıktısı `aarch64`
- [ ] `sistemi_hazirla()` kaydı saklandı
- [ ] Sağlayıcı listesi saklandı; hızlandırma hâlâ `NOT_TESTED`
- [ ] Kamera düğümü seçildi ve resmî boru hattı ayrıca yazıldı
- [ ] V19 ONNX dosyası kartta, girdi 1×3×320×320
- [ ] Beş sınıf sırası mil, rulman, pul, segman, kapak
- [ ] Model yokken kapı `model_yok` verdi
- [ ] Karar kapısı reçetesizken `karar_motoru_yok` verdi
- [ ] `hazir()` false kaldı
- [ ] Ağ kapalıyken aynı kapılar tekrarlandı
- [ ] `free` ve `nproc` notu alındı; FPS ve P95 boş
- [ ] Kalibrasyon `validated` değil; `gap_mm` null
- [ ] `tidl_dogrulandi` false
- [ ] Bağımsız montaj oturumu yokken `sonuc.json` yazılmadı
