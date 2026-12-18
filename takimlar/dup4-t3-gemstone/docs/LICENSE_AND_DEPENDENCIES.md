# Lisans ve bağımlılık denetimi

Bu not `feature/full-integration` üzerindeki dosyaları okur. Yeni paket kurulmadı. Sabit sürüm olmadığı için tekerleklerin içindeki lisans dosyaları yeniden okunmadı. Uyumluluk iddiası yoktur.

## Takım yazılımı

`LICENSE` MIT License metnidir. Telif satırı `Copyright (c) 2026 DUP4 T3 GEMSTONE` şeklindedir. Bu metin, bu klasördeki takım yazılımını kapsar. Üçüncü taraf paketini veya model ağırlığını MIT yapmaz.

Depoda Ultralytics, OpenCV, NumPy veya ONNX Runtime kaynak ağacı yoktur. `src/vision/runtime.py`, `capture.py`, `calibrate.py` ve `events.py` takım pilotundan uyarlanmıştır. Başlıkları kaynak dalı ve paket lisans adlarını taşır. Bu dosyalar üçüncü taraf kütüphanenin kopyası değildir.

## Paket lisansları

| Parça | Lisans adı | Bu depoda |
| --- | --- | --- |
| Python | PSF License Agreement | Jüri ve kart yorumlayıcısı. Metin bu depoya konmadı |
| NumPy | BSD-3-Clause | `requirements-vision.txt` aralığı. Sabit sürüm yok |
| OpenCV | Apache-2.0 | Aynı dosyada `opencv-python`. Tekerlek içi ek bileşenler taranmadı |
| ONNX Runtime pip paketi | MIT | Aynı dosyada `onnxruntime`. Karttaki TI derlemesi bu paket değildir |
| jsonschema | MIT | Yalnız yerel şema testi. Jüri dosyasına yazılmaz |
| Ultralytics YOLO paketi ve yayınladığı başlangıç ağırlıkları | AGPL-3.0 | Paket kaynak ağacı depoda yoktur. `model/v19_best.pt` ve `model/v19_best.onnx` bu ağırlıktan türetilmiştir |

PyTorch, Colab not defterinde adıyla geçer. Bu denetim sabit bir PyTorch sürümünün lisans dosyasını okumadı.

## Ağırlıklar

Yazılım lisansı ile ağırlık lisansı ayrıdır. MIT `LICENSE`, bir ONNX veya `.pt` dosyasının lisansını değiştirmez. `model/v19_best.pt` ve `model/v19_best.onnx` Ultralytics YOLO11n başlangıç ağırlığından türetilmiştir. AGPL-3.0 koşulları bu ağırlık ve türetilmiş model için ayrıca durur. Takımın MIT metni bu koşulların yerine geçmez. Birlikte dağıtım çözülmedi. Bu yüzden ağırlık dosyaları depoya konmaz. Uyumluluk iddiası yoktur.

AGPL-3.0 güçlü copyleft lisansıdır. Takımın MIT metni onun yerine geçmez. Birlikte dağıtımın nasıl yapılacağı bu notta çözülmedi.

## Kurulum dosyaları

`requirements.txt` yalnız açıklama satırı taşır. Jüri `pip install -r requirements.txt` çalıştırdığında kurulacak paket yoktur.

`apt.txt` boştur. Kurulacak sistem paketi yazılmaz.

`requirements-vision.txt` geliştirme makinesi içindir. Aralıklar şunlardır: `numpy>=1.24,<3`, `opencv-python>=4.8`, `onnxruntime>=1.16`, `jsonschema>=4.17`. Jüri dosyasına ve O1 kurulumuna bağlanmaz.

## O1

Karttaki TI ONNX Runtime üzerine pip `onnxruntime` kurulursa TI derlemesinin yerini pip paketi alabilir. Bu, belgedeki bilinen bozma yoludur. `opencv-python` ve `numpy` aralıkları da TI imajına karşı denenmedi. Güvenli diye yazılmaz. `jsonschema` kart çıkarımı için gerekmez.

O1 testi, `source /opt/t3-edgeai-env` sonrası kartın kendi çalışma ortamını kullanır. `requirements-vision.txt` o ortamda kurulmaz.

## Ağ

Ağ isteyen işler şunlardır:

- `pip install -r requirements-vision.txt`
- Colab oturumunda PyTorch veya Ultralytics kurulumu
- Ultralytics başlangıç ağırlığının ilk indirilmesi
- Kartta bir kez `sudo apt install t3-gem-o1-edgeai git`

`requirements.txt` paket satırı içermediği için jüri kurulumunda indirilecek takım paketi yoktur. Uygulama kodu çalışırken model indirmez. Çıkarım, kurulum bittikten sonra internetsiz ve yalnız O1 üzerinde planlanır. Bu plan kartta uygulanmadı.
