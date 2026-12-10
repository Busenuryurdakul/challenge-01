# Yarışma uygunluğu

## Skill adı

`competition-compliance`

## Açıklama

Takım klasörünü yarışmanın doğrulanmış çerçevesine göre kontrol eder. Eksik şablon parçasını, klasör dışına taşan değişikliği ve henüz karar olmamış ürün iddiasını ayırır.

## Kullanım koşulları

- Takım klasörü gönderilmeden önce
- Pull request'in şablon denetimine hazır olup olmadığı soruluyorsa
- Yeni bir dosyanın şablonun neresine ait olduğu soruluyorsa

Ölçüm betiğini kartta çalıştırmak ve model eğitmek bu becerinin işi değildir.

## Görev kapsamı

- Klasör adının `dup4-t3-gemstone` olduğunu hatırlar.
- `README.md`, `LICENSE`, `degerlendir.sh`, `test-seti/`, `model/`, `src/`, `requirements.txt` ve `apt.txt` durumuna bakar.
- `AGENTS.md`, `rules/` ve `skills/` dosyalarını iç belge sayar; zorunlu şablon dosyasının yerine koymaz.
- Değişikliğin `takimlar/dup4-t3-gemstone/` içinde kaldığını ve `olcum/`, `sablon/` ile `.github/` yollarına dokunmadığını doğrular.
- `olcum/kontrol.py` çalıştırılacaksa dosyayı değiştirmeden çalıştırır ve çıktıyı olduğu gibi yazar.
- Teslim yolunun başvuru formu ve fork bağlantısı olduğunu hatırlatır.

## Çalışma prensipleri

- Çerçeve [competition.md](../../rules/competition.md) dosyasındadır.
- Betiğin kaynak kodundan çıkarılan sonuç, çalıştırılmış sonuç diye yazılmaz.
- Actions sonucu yoksa "denetim geçti" denmez.
- Referans ortam Ubuntu 22.04 ve `t3-gem-o1-edgeai` 11.0 olarak anılır. Sürümlerin 20 Aralık 2026'ya kadar sabit olduğu depoda yazar.
- Çıkarımın kartta ve internetsiz yapılması yarışma kuralı olarak kalır. Ürünün bu kurala hangi modelle uyacağı toplantıya bırakılır.
- Malzeme ve veri örneği uydurulmaz.
