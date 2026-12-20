# Lisans ve bağımlılık denetimi

Bu not `feature/full-integration` üzerindeki dosyaları ve 18 Aralık 2026'da açılan resmî kaynakları okur. Yeni paket kurulmadı. Uyumluluk iddiası yoktur.

Kaynaklar:

- Şartname PDF, madde 3, 4, 5 ve 8: `https://cdn.t3kys.com/media/uploads/2026/12/04/J4bQqry8vLltS0VfSmDe2QBpabTC2WSx.pdf`
- Referans repo kök `README.md` lisans bölümü ve `sablon/LICENSE`
- Ultralytics lisans sayfası: `https://www.ultralytics.com/license`
- YOLO11 belgesi: `https://docs.ultralytics.com/models/yolo11/`
- HuggingFace `Ultralytics/YOLO11` model kartı
- Ultralytics deposundaki `LICENSE` metni, AGPL-3.0: `licenses/AGPL-3.0.txt`

## Takım yazılımı

`LICENSE` MIT License metnidir. Telif satırı `Copyright (c) 2026 DUP4 T3 GEMSTONE` şeklindedir. Gövde `sablon/LICENSE` ile aynıdır. Bu aşamada MIT metni değiştirilmedi.

Şartname madde 3, çalışmaların referans repodaki lisans koşullarına tabi olduğunu yazar. Referans repo bu lisansı MIT olarak gösterir. `olcum/kontrol.py` lisans gövdesinin şablondan farklı olmasını hata sayar. Yalnız Copyright satırı değişebilir.

MIT metni üçüncü taraf paketini veya model ağırlığını MIT yapmaz.

## Ultralytics YOLO11n ve V19 ağırlıkları

Ultralytics YOLO11 belgesi YOLO11'in AGPL-3.0 ile yayımlandığını ve YOLO11 ile eğitilen modellerin, YOLO11 başlangıç ağırlığından başlansa da, varsayılan olarak AGPL-3.0 olduğunu yazar. Ultralytics lisans sayfası eğitilmiş bütün YOLO modellerinin varsayılan olarak AGPL-3.0 olduğunu yazar. Aynı sayfa, AGPL yolunun tüm projenin AGPL-3.0 ile açılmasını istediğini ve kapalı kaynak için Enterprise License gerektiğini yazar.

Yerel ürün dosyaları `v19_best.pt` ve `v19_best.onnx` YOLO11n başlangıç ağırlığından türetilmiştir. ONNX dışa aktarımı bu türetmeyi ortadan kaldırmaz. Bu iki dosya AGPL-3.0 kapsamındaki türev model olarak ele alınır. Takımın MIT metni bu dosyaları MIT yapmaz.

AGPL-3.0 madde 5, değiştirilmiş kaynak sürümünün bir bütün olarak bu lisansla verilmesini ister. Madde 6, kaynak dışı biçim dağıtılırken Corresponding Source'un da verilmesini ister. Ultralytics'in kendi açıklaması Corresponding Source kapsamına büyük uygulamayı, betikleri, yapılandırmayı ve gerektiğinde model ağırlıklarını katar. Bu, Ultralytics'in yayımladığı yükümlülük açıklamasıdır. Bu not hukuki uygunluk kararı vermez.

## MIT ve AGPL birlikte dağıtım

Görülen yükümlülükler şunlardır. Hiçbiri bu aşamada kapatılmış sayılmaz.

- Yarışma ve `kontrol.py`, takım `LICENSE` dosyasının MIT gövdesinde kalmasını ister.
- Ultralytics, YOLO kodu, mimarisi, eğitim hattı veya eğitilmiş model kullanıldığında ya tüm projenin AGPL-3.0 ile açılmasını ya da Enterprise License alınmasını ister.
- AGPL-3.0, kapsanan eserin MIT olarak yeniden lisanslanmasına izin vermez.
- MIT kod, AGPL eserle birleşik bir iş olarak dağıtılırsa AGPL koşulları o birleşik dağıtıma da uygulanabilir. Ayrı ve bağımsız işlerin yan yana durması AGPL metninde "aggregate" olarak ayrılır. V19 çıkarımı, Observation uyarlaması ve karar hattı aynı teslimde birlikte çalıştığı için bu ayrım burada doğrulanmış sayılmaz.
- Ağırlık veya ONNX dağıtılırsa alıcıya AGPL-3.0 metni, telif ve değişiklik bildirimleri, garanti reddi ve Corresponding Source verilmelidir. Kaynak; eğitim ve çıkarım betikleri, yapılandırma ve modeli üretmek için gereken betikleri kapsar.
- Enterprise License bu depoda yoktur.

Bu çelişki çözülmeden `v19_best.onnx` ve `v19_best.pt` yayımlanmaz. HuggingFace veya Kaggle'a koymak da aynı dağıtımdır; indirme adresi lisans yükümlülüğünü kaldırmaz.

## Görseller

Şartname madde 4, eğitim veri setinin paylaşılmasını zorunlu tutmaz; kaynağın, boyutun, içeriğin ve etiket biçiminin yazılmasını ister. Madde 8, veri seti ve modelin hukuka uygun alınmasını ve lisans koşullarının ihlal edilmemesini ister. Madde 5, jüri test verisinin repoda olmasını ister.

Yerel V19 paketi 2.026 eğitim, 172 doğrulama ve 301 test görüntüsü yazar. `training/v19/OKU.md` video paylaşım izinlerinin doğrulanmadığını yazar. Eğitim ve doğrulama görüntüleri bu yüzden depoda yoktur.

`kutu-test-seti/` içindeki 301 görüntü, yereldeki `training/v19/veri/images/test` dosyalarıyla SHA-256 olarak birebir aynıdır. Bu 301 dosya `e884560` ile zaten paylaşılmıştır. Video paylaşım izni bu sette de doğrulanmış değildir. İzin kaydı bulunamadı.

`training/v19/KAYNAKLAR.txt` Wikimedia yardımcı fotoğraflarını ve lisans adlarını listeler. Bu dosyaların bir kısmı yerel eğitim klasöründe durur. Eğitim görüntüleri yayımlanmadığı için bu aşamada o fotoğraflar dağıtılmaz. Atıf metni yine de `THIRD_PARTY_NOTICES.md` içindedir.

`ui/gorsel/parca-seti.png`, `kutu-test-seti/goruntuler/yesil.png` ile aynı SHA-256 değerindedir. Diğer beş arayüz görselinin kaynak ve izin kaydı bu depoda yoktur.

Sıralı montaj `test-seti/` fiziksel oturum içermez.

## Paket lisansları

| Parça | Lisans adı | Bu depoda |
| --- | --- | --- |
| Python | PSF License Agreement | Jüri ve kart yorumlayıcısı. Metin bu depoya konmadı |
| NumPy | BSD-3-Clause | Referans ortam sağlar. `requirements-vision.txt` aralığı. Sabit sürüm yok |
| OpenCV | Apache-2.0 | Referans ortam sağlar. Tekerlek içi ek bileşenler taranmadı |
| ONNX Runtime pip paketi | MIT | Geliştirme makinesi. Karttaki TI derlemesi bu paket değildir |
| TI ONNX Runtime / Edge AI 11.0 | Kart paketinin kendi koşulları | Bu denetim TI paket lisans dosyasını okumadı |
| jsonschema | MIT | Mesaj sözleşmesi. Jüri `requirements.txt` dosyasında `4.26.0` olarak sabittir |
| PyTorch | Bu denetimde sabit sürüm lisansı yeniden okunmadı | Eğitim ortamı. Jüri `requirements.txt` dosyasına yazılmaz |
| Ultralytics YOLO paketi ve YOLO11n ağırlıkları | AGPL-3.0 | Paket kaynak ağacı depoda yoktur. V19 ağırlıkları bu ağırlıktan türetilmiştir |

Ayrıntılı üçüncü taraf listesi `THIRD_PARTY_NOTICES.md` içindedir.

## Kurulum dosyaları

`requirements.txt` yalnız `jsonschema==4.26.0` kurar. Temiz O1 kartında `jsonschema` yoktur ve değerlendirme onsuz `ModuleNotFoundError` ile durur (`o1-sonuclar/2026-12-20-kapanis/kayit.json`). Çıkarım kodu `cv2`, `numpy` ve `onnxruntime` ister. Referans ortam bu paketleri sağlar diye kök README yazar. Bu makinede O1 ortamı yoktur; kartta sağlandığı burada yeniden ölçülmedi.

`apt.txt` boştur. Kurulacak sistem paketi yazılmaz.

`requirements-vision.txt` Windows geliştirme makinesi içindir. Aralıklar şunlardır: `numpy>=1.24,<3`, `opencv-python>=4.8`, `onnxruntime>=1.16`, `jsonschema>=4.17`. Jüri dosyasına ve O1 kurulumuna bağlanmaz. Aralıklar `paket==sürüm` biçiminde sabitlenmedi; bu dosya jüri kurulumuna girmez.

Karttaki TI ONNX Runtime üzerine pip `onnxruntime` kurulmaz. `requirements-vision.txt` O1 üzerinde kurulmaz.

## Ağ

Ağ isteyen işler şunlardır:

- `pip install -r requirements-vision.txt`
- Colab oturumunda PyTorch veya Ultralytics kurulumu
- Ultralytics başlangıç ağırlığının ilk indirilmesi
- Kartta bir kez `sudo apt install t3-gem-o1-edgeai git`

Uygulama kodu çalışırken model indirmez. `indir.txt` yoktur. Çıkarım, kurulum bittikten sonra internetsiz planlanır. Bu plan kartta uygulanmadı. Ağırlık depoda olmadığı için temiz kopya çıkarım yapamaz.
