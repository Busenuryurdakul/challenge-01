# Model dağıtımı

Bu not yarışma teslim kuralını ve V19 ağırlıklarının bugünkü dağıtım durumunu ayırır. Lisans uyumluluğu iddiası yoktur. Ayrıntılı lisans okuması `docs/LICENSE_AND_DEPENDENCIES.md` içindedir.

## Şartname ve repo kuralı

Şartname madde 4: eğitilen model repo dışında yüklenecekse kaynak HuggingFace veya Kaggle olur. Madde 5: teslimde model dosyaları veya HuggingFace/Kaggle bağlantıları bulunur. Kurulum bittikten sonra çıkarım internet istemez.

Referans repo ve `olcum/kontrol.py`:

- Model dosyaları `model/` altında durabilir.
- Repo dışı dosya yalnız HuggingFace veya Kaggle `https` adresinden, `model/indir.txt` içinde `dosya_adı adres SHA256` satırıyla verilir.
- Jüri kurulumu internet açıkken `indir.txt` dosyalarını indirir ve SHA-256 doğrular.
- `degerlendir.sh` internetsiz çalışır. Çalışma sırasında indirme olmaz.

İki yol da dağıtımdır. `indir.txt` yazmak ağırlığı yayımlamakla aynı lisans sorusunu açar.

## Yerel dosya kimliği

Bu değerler 18 Aralık 2026'da yerel kopyadan yeniden ölçüldü. Dosyalar depoda yoktur.

| Dosya | Bayt | SHA-256 |
| --- | --- | --- |
| `v19_best.onnx` | 10441808 | `a83b130f5a8a6d924443677f83c9f02dcc7f1b1151b33be21776d7303e35229d` |
| `v19_best.pt` | 5426586 | `54365719df9cd14a13e45b69814a0748f3272067207f0dfa3837712be6821013` |

`training/v19/` altındaki aynı adlı kopyalar aynı özeti taşır. Giriş `1×3×320×320`, çıkış `1×9×2100`. İki dosya da 50 MB uyarı sınırının altındadır. Boyut, yayımlamaya engel değildir.

## Önerilen yöntem

Lisans ve görsel izinleri kapanmadan önerilen yöntem ağırlığı yayımlamamaktır. `model/` altında yalnız `README.md` durur. `indir.txt` yazılmaz. Temiz kopyada kenar kapısı `model_yok` verir. Bu, eksik modeli gizlemez.

Yükümlülükler kaptan tarafından kapatılırsa, boyut küçük olduğu için doğrudan `model/` altına koymak jüri için yeterlidir. O yolda kurulum sırasında model indirmek gerekmez. HuggingFace veya Kaggle ikinci yoldur; o durumda `indir.txt` üç alanlı yazılır ve çıkarım yine yerel dosyadan yapılır.

Hangi yol seçilirse seçilsin:

- Çıkarım kodu ağa çıkıp model indirmez.
- Windows geliştirme ortamı `requirements-vision.txt` kullanır. O1, `/opt/t3-edgeai-env` ve TI ONNX Runtime kullanır. Pip `onnxruntime` karta kurulmaz.
- `LICENSE` MIT gövdesi bu notla değiştirilmez.

## Bugünkü engel

- AGPL-3.0 dağıtım yükümlülükleri kapatılmadı. Enterprise License yok.
- Yarışma MIT `LICENSE` şartı ile Ultralytics'in tüm projeyi AGPL-3.0 ile açma açıklaması birlikte çözülmedi.
- Video paylaşım izinleri doğrulanmadı. `kutu-test-seti/` içindeki 301 görüntü yerel test bölümüyle aynıdır.
- `kontrol.py` model dosyası ve `indir.txt` yokken hata verir. Bu hata, ağırlık yayımlanmadan kapanmaz.

`docs/LICENSE_AND_DEPENDENCIES.md` kaynak listesini ve açık yükümlülükleri tutar.
