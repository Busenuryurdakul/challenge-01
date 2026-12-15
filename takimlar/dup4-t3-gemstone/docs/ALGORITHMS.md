# Algoritma sınırları

Bu belge mevcut kodun ne yaptığını ayırır. Yeni karar kuralı yazılmaz. Kartta ölçülmemiş süre veya doğruluk yazılmaz.

## Tamamlanan

### MCRA

`src/recovery/state_graph.py` ve `src/recovery/mcra.py` eşit maliyetli BFS uygular. Her izinli işlem 1 maliyetindedir. Durumlar `FULL`, `PARTIAL`, `MISSING` ve `UNKNOWN` değerleridir. `UNKNOWN`, `FULL` veya `MISSING` sayılmaz. `INSPECT` kenar üretmez. Üretim reçetesi doğrulanmadan arama üretim planına dönüşmez. Ayrıntı `docs/MCRA.md` içindedir. Bu arama Micro F1 hesabına girmez.

### Recover

`src/recovery/recover.py` bir Decision mesajı ve reçete alır. Şema durumları `PLAN_FOUND`, `NO_VALID_PLAN` ve `NOT_REQUIRED` olarak kalır. `PLAN_FOUND` uygulanmış düzeltme değildir. `E04` ve çözülmemiş `UNKNOWN` başarı sayılmaz. Ayrıntı `docs/RECOVER.md` içindedir.

### Verify

`src/recovery/verify.py` plandan sonra daha yeni gözlem ve karar gelmeden doğrulama yazmaz. Açık hata varken kapanış başarısı yazılmaz. Doğrulanmamış toleransla E02 başarısı yazılmaz. Ayrıntı `docs/VERIFY.md` içindedir.

### Micro F1

`src/evaluation/metrics.py` karar noktasında hata kodunun varlığını ve yokluğunu sayar. Gövde `2TP / (2TP + FP + FN)` şeklindedir. A, B, C ve D aynı karar noktalarını ve E01–E04 evrenini kullanır. Payda sıfırsa gövde yazılmaz. MCRA ve Verify ayrı rapordadır.

### Görüntü uyarlaması

`src/vision/adapter.py` tespit üretmez. Pilot satırını dondurulmuş Observation kaydına çevirir. Sınıf sırası 0 mil, 1 rulman, 2 pul, 3 segman, 4 kapaktır. Giriş hedefi 320×320 olarak durur. Pilot kutusu sol, üst, sağ, alttan sol, üst, genişlik, yüksekliğe döner. Aynı parçaya iki tespit düşerse veya kutu geçersizse görünürlük `UNKNOWN` olur ve kutu yazılmaz. Görülmeyen parça eksik sayılmaz. Kalibrasyon `validated` değilse `gap_mm` null kalır.

`src/vision/runtime.py` pilot oturum kodunu taşır. Bu depoda ONNX dosyası olmadığı için kart başarısı değildir. Kenar kapısı `src/edge/inference.py` model yokken oturum açmaz.

## Bekleyen

### Karar motoru

`KararBaglanti.karar` `karar_motoru_yok` üretir. Predict, Detect, DAMA ve ADG bu depoda yoktur. E01–E04 kümesi bu bağlantıdan üretilmez. Görünürlük `OCCLUDED` veya `UNKNOWN` ise karar durumu yalnız `UNKNOWN` olabilir. Bu kural sözleşme belgesindedir. Uygulama karar modülünü bekler.

### E02 ölçüsü

Ölçü `gap_mm` alanındadır. Karşılaştırıcı ve tolerans doğrulanmış reçetede duracaktır. Şu anki üretim reçetesinde tolerans null'dur. Sayı uydurulmaz.

### TIDL ve kamera

YOLO çıkarımının TIDL üzerinde, geometri ve karar döngüsünün ARM CPU üzerinde kalması planlandı. Ayrım ölçülmedi. Kamera kapısı akış açmaz. Belirli bir GStreamer boru hattı bu depoda yoktur.

### Jüri betiği

`degerlendir_v13.sh` hazırlık çalıştırıcısıdır. Model, bağımsız oturum, karar motoru veya doğrulanmış reçete yoksa durur ve resmi `sonuc.json` bırakmaz. `degerlendir.sh` bu belgeyle değiştirilmez.
