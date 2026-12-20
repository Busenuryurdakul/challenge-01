# Tam hazırlık planı

Dal: `feature/tam-hazirlik`. Taban: `teslim/final` (`e66e47f`). Tarih: 20 Aralık 2026. Teslim dalı değiştirilmedi. Bu dal başarılı olursa `teslim/final` içine alınır.

Teslim tarihi depoda 20 Aralık 2026 23.59 olarak yazılıdır. Çelişkide şartname geçerlidir.

## Bu dalda doğrulanan durum

| Denetim | Ortam | Sonuç |
| --- | --- | --- |
| `python3 olcum/kontrol.py --takim dup4-t3-gemstone` | WSL Ubuntu, commit'li LF kopya | `uygun` |
| Aynı denetim | Windows çalışma kopyası | Hata. `olcum/kontrol.py` Windows yolunu bash'e ters bölüyle verir. Resmî betik değiştirilmez |
| `src/degerlendir.py`, V19, 301 görüntü | Windows, yerel CPU | Kutu F1 0,99884, 1296/2/1, `o1_olcumu` 0 |
| `pytest tests` | Windows, Python 3.14 | 259 geçti, 7 atlandı, 0 hata |

Depodaki `degerlendir.sh` ve `degerlendir_v13.sh` blob'ları LF'tir. GitHub'dan çekilen kopya etkilenmez.

## Bu dalda yapılan düzeltmeler

- `.gitattributes`: `*.sh` her çıkışta LF olur. Windows çalışma kopyasında `core.autocrlf=true` iken `degerlendir.sh` CRLF çıkıyordu. Bu kopyadan alınan `git archive` Linux bash'te `unexpected end of file` verdi. Karta Windows'tan aktarılan paket de bu yoldan geçer.
- `tests/test_segman_geometri.py`: `gelistirme/v24/` `.gitignore` içindedir. Kareler yokken beş test hata yerine atlanır. Doğrudan çalıştırmadaki atlama mesajı korunur.
- `tests/test_yuva_otomatik.py`: `yuva_otomatik.calistir()` izlenen `gelistirme/kalibrasyon_aday/` dosyalarının üzerine yazıyordu. Test bitince dosyalar önceki baytlarına döner.

## Teslimden önce: insan işi

| Madde | Durum | Yapılacak |
| --- | --- | --- |
| Üye GitHub kullanıcı adları | README'de yazılmadı | Üç rolün kullanıcı adı `README.md` takım bölümüne yazılır |
| Demo videosu | Yerel taslak `DUP4_Montaj_Demo.mp4`, 35,6 sn, sentetik | YouTube'a yüklenir, bağlantı README demo başlığına yazılır. Sentetik olduğu açıklamada kalır |
| Başvuru formu | Gönderilmedi | Fork bağlantısı ve video bağlantısı forma girilir |
| `teslim/final` uzak dalı | Uzak uç `b3a3b94`. Yerel uç üç commit ileride, yaklaşık 30 bin geliştirme dosyası | Bu commit'lerin gönderilip gönderilmeyeceğine karar verilir. Jüri yolu uzak uçta tamamdır |
| Model lisansı | V19 ONNX depoda. AGPL-3.0 notu README'de | Takım kararı yazılır. MIT metni ağırlık lisansını değiştirmez |

## Kart oturumu: jüri ortamının birebir denemesi

`olcum/calistir.py` O1 kartında hiç çalıştırılmadı. Jüri bu komutu `sudo` ile ve `degerlendir.sh` için internetsiz çalıştırır.

1. Kartta `sudo apt-get update && sudo apt-get install -y t3-gem-o1-edgeai git`.
2. Fork GitHub'dan klonlanır, `teslim/final` çıkarılır. Windows arşivi kullanılmaz.
3. Repo kökünden `sudo python3 olcum/calistir.py --takim dup4-t3-gemstone`.
4. `kurulum.log` okunur: aarch64 üzerinde `opencv-python-headless==4.10.0.84` ve `jsonschema==4.23.0` kurulumu, sistem NumPy 1.26.4 ile uyum.
5. `calistirma.log` ve `sonuc.json` okunur. Kart FPS, ortalama ve P95 gecikme, RAM yalnız bu koşudan README'ye yazılır. `o1_olcumu` değeri bu koşuda ayrıca kontrol edilir.
6. Çıktılar kapanmadan önce SHA256 ile bilgisayara alınır: `o1-sonuclar/`.

20 Aralık sabah oturumunda temiz kartta `jsonschema` yoktu. `teslim/final` bu paketi `requirements.txt` içinde sabitler; jüri kurulumunun bunu kurduğu kartta doğrulanmadı.

## Teslimden sonra: ölçülmemiş kısım

- Bağımsız sıralı karar oturumu ve insan doğrulamalı `expected.json`. Karar noktası Micro F1 bunsuz yazılmaz.
- Üretim reçetesinin fiziksel doğrulaması. E02 toleransı ölçülmeden yazılmaz.
- Gerçek kamera bağlantısı ve düzenek fotoğrafı.
- TIDL derlemesi ve hızlandırıcı ile CPU karşılaştırması.
- Python 3.10 ve Ubuntu 22.04 üzerinde `requirements.txt` kurulumunun ayrıca denenmesi. Bu makinedeki WSL Ubuntu 26.04 ve Python 3.14'tür; jüri ortamını temsil etmez.

## Birleştirme ölçütü

Bu dal `teslim/final` içine şu koşullarla alınır:

- `olcum/kontrol.py` Linux kopyada `uygun` kalır.
- `degerlendir.sh` aynı `sonuc.json` değerlerini yazar.
- Testler hata vermez ve izlenen dosya bırakmaz.
- README'ye yalnız ölçülmüş değer girer.
