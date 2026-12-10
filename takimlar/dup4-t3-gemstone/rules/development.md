# Geliştirme kuralları

## Amaç

Takım üyelerinin aynı çalışma düzenini kullanması. Ürün mimarisi ve teknoloji seçimi bu belgenin konusu değildir.

## Düzenleyici

Üyeler kendi düzenleyicilerini kullanır. Ortak belgeler `AGENTS.md`, `rules/` ve `skills/` altındaki düz Markdown dosyalarıdır. Bir düzenleyicinin bu dosyaları kendiliğinden yüklediği varsayılmaz. Göreve başlamadan önce ilgili dosya okunur.

## Nerede çalışılır

- Değişiklik `takimlar/dup4-t3-gemstone/` içinde kalır.
- `olcum/`, `sablon/`, `.github/` ve kök dosyalar takım işiyle değiştirilmez.
- Mevcut yerel denemeler ve kayıt dışı dosyalar, ayrı bir karar olmadan silinmez.
- Feature branch kullanılır. Ayrıntı [github.md](github.md) içindedir.

## Nasıl ilerlenir

- Toplantıda bağlanmamış bir ürün kararı, belgede ve kodda kesinmiş gibi yazılmaz. Öneri olarak işaretlenir.
- Yeni bağımlılık, ihtiyaç somutlaşmadan eklenmez. Sürüm, yarışma şablonunun istediği biçimde sabitlenir: Python paketinde `paket==sürüm`, sistem paketinde `paket=sürüm`.
- Eğitim ve araç betikleri, referans denetimin kullandığı Python 3.10 ile de çalışacak sözdiziminde yazılır. GitHub Actions takım denetimini Python 3.10 ile kurar.
- Kart üzerindeki çıkarım ile eğitim ortamı ayrı tutulur. Colab eğitim içindir. Çıkarımın kartta ve bağlantısız çalışması yarışma kuralıdır; ürünün buna nasıl bağlanacağı toplantıda seçilir.
- Ayrı bir test çerçevesi kurulmaz. Yarışmanın ölçüm girişi takım klasöründeki `degerlendir.sh` betiğidir.
- Üretilen önbellek ve ölçüm çıktısı commit edilmez. Deponun kök `.gitignore` dosyası `__pycache__/` ve `sonuclar/` yollarını zaten yok sayar.

## İnceleme

Değişiklik pull request ile görünür olur. Birleştirme takım kaptanının kontrolündedir. İnceleme ölçütü [code-review](../skills/code-review/SKILL.md) dosyasındadır.
