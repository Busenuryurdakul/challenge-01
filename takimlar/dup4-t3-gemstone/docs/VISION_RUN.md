# Görüntüden V1.3 gözlemine

Takım dizininde çalışın. Geliştirme ortamında requirements-vision.txt ve pytest kullanılır. Kartın TI çalışma ortamını pip ile değiştirmeyin.

## Fiziksel veri ve model

1. Sabit kamera, aynı odak ve ölçüm düzlemi ile çalışın. Her söküp takma denemesine ayrı oturum kimliği verin. Normal montaj, eksik pul veya segman, açıklık, hatalı sıra, erken kapatma ve örtülme örneklerini ayrı kaydedin.
2. Ortak Drive kısayolunda physical_v1/images ve physical_v1/labels altında train, val, test dizinlerini oluşturun. Aynı fiziksel oturum tek bölümde kalır. Örnek dosya çifti A01__001.jpg ve A01__001.txt. Kimlikler sırasıyla mil, rulman, pul, segman ve kapak için 0–4. Her satır sınıf ve normalize merkez x, merkez y, genişlik, yükseklik içerir. Görünmeyen parçaya kutu çizmeyin.
3. training/notebooks/01_physical.ipynb dosyasını Colab'da çalıştırın. Veri kontrolü her bölümde beş sınıfı da arar. İnsan kontrolü ve fiziksel oturum ayrımı ayrıca gereklidir. Aday model 06_Results altına yazılır. PT test sonucu ONNX veya kart ölçümü sayılmaz.

## Kamera ve ölçek

    export PYTHONPATH="$PWD/src"
    python -m vision.capture 0 ref.png
    python -m vision.calibrate ref.png GERCEK_MM setup.json
    python -m vision.verify_scale setup.json checks.json TOLERANS_MM validated.json

GERCEK_MM ve TOLERANS_MM yerine ölçülen mesafeyi ve ekipçe belirlenen toleransı girin. checks.json bir JSON listesidir. Her kayıtta frame (benzersiz dosya adı), size ([genişlik, yükseklik]), reference_mm (bilinen mesafe), pixels (aynı mesafenin piksel karşılığı) bulunur. En az üç ayrı kontrol karesi kullanın. Araç beyan edilen yerel ölçeği denetler. Lens bozulmasını veya rulman açıklığı algoritmasının doğruluğunu kanıtlamaz.

## Model bağlantısı

    PYTHONPATH=src python training/check_bridge.py model/pilot.onnx synthetic/images/test
    PYTHONPATH=src python -m pytest -q tests

İlk komut önceki pilot arşivindeki model ve görüntüleri kullanır. vision.bridge.OnnxGozlem.message her kareyi model, ROI ve GorselBaglanti üzerinden geçirir. sid oturum, index kare, ms zaman, point karar noktasıdır. Gerçek kamerada source="camera" kullanılır. Operatör görünürlüğü bilinmiyorsa UNKNOWN korunur. Bir kutunun yokluğu eksik parça kararı üretmez. KararBaglanti hâlâ takımın DAMA/ADG motorunu bekler.

## TIDL denemesi

TI derleme ortamında fiziksel eğitim bölümünden en az 20 temsilî kare kullanın. Yeni bir artifacts dizini seçin.

    PYTHONPATH=src python -m vision.runtime physical_v1/images/train --model candidate.onnx --mode compile --artifacts artifacts

Kartta aynı model, artifacts ve gerçek kalibrasyon dosyasını kullanın.

    PYTHONPATH=src python -m vision.runtime 0 --model candidate.onnx --mode tidl --artifacts artifacts --config validated.json --limit 300 --out board.jsonl

Bu komut ham pilot gözlemlerini kaydeder. Profilde hızlandırılan katmanları inceleyin. Aynı kayıt üzerinde CPU ve TIDL kutularını, gecikmeyi ve bellek kullanımını karşılaştırın. Donanım ölçümü ve bağımsız oturumlar olmadan yarışma sonucu vermeyin.

## Etiket önerisi

    PYTHONPATH=src python training/propose_labels.py model/pilot.onnx ham_oturum taslaklar

Yeni dizin gereklidir. review.jsonl içindeki tüm öneriler inceleme bekler. Boş dosyalar dahil her görüntüyü insan kontrolünden geçirin. Eksik kutuları ekleyin, yanlış sınıfları düzeltin. Bağımsız test etiketlerini öneri kullanmadan hazırlayın.

## Yerel doğrulama

008b610 tabanı, Python 3.13, CPU. Pilot arşivindeki 40 sentetik test karesinin her biri görünürlük girdisi olmadan ve tüm yuvalar görünür varsayılarak işlendi. 80 mesaj şemadan geçti. 175 kutu bir doğruluk metriği değildir. Kamera, gerçek montaj, DAMA/ADG ve TIDL ölçülmedi. Taslak üreticinin 40 dosyası etiket biçimi kontrolünden geçti. Defterin veri denetimi, dosya adları oturum__kare biçimine çevrilen 200 sentetik örnekte çalıştı. Fiziksel eğitim çalıştırılmadı.

110 testin 108'i geçti. Başlangıçta da başarısız olan test_eski_deneme_duruyor_ve_cevap_sizmiyor ve test_kare_daire_resmi_sonuc_yazmaz eski test-seti/goruntuler dizinine bağımlı. Bu dala eski yarışma ağırlıkları veya test verisi eklenmedi. Ayrı tests/fixtures/legacy örnekleriyle yanlış veri kümesinin reddi doğrulandı.
