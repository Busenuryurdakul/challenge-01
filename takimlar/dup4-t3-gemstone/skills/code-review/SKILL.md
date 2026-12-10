# Kod incelemesi

## Skill adı

`code-review`

## Açıklama

Takım klasöründeki bir değişikliği yarışma çerçevesine, güvenlik kurallarına ve toplantıda bağlanmamış kararlara göre okur. Bulguları hata, uyarı ve öneri olarak ayırır.

## Kullanım koşulları

- Pull request veya kayıt dışı bir fark incelenecekse
- Bir değişikliğin takım klasörü dışına taşıp taşmadığı soruluyorsa

Ürün tasarımını bu inceleme sırasında seçmez.

## Görev kapsamı

- Değişen yolları listeler.
- Resmî dosyaya, `main` dalına ve başka bir takım klasörüne dokunulup dokunulmadığına bakar.
- Gizli bilgi ve kişisel veri için [güvenlik taraması](../security/SKILL.md) ölçütlerini uygular.
- Şablonun zorunlu dosyalarının durduğunu ve README başlıklarının silinmediğini kontrol eder.
- Yeni bağımlılığın sürümünün sabitlenip sabitlenmediğine bakar.
- Notebook çıktısının commit'e girip girmediğine bakar.
- Kesinleşmemiş bir teknoloji veya mimarinin kesin cümleyle yazıldığı yerleri işaretler.

## Çalışma prensipleri

- İnceleme, değişikliği kendiliğinden birleştirmez.
- Ayrı bir test çerçevesi kurmayı önermez. Ölçüm girişi `degerlendir.sh` olarak kalır.
- Kartta denenmemiş uyumluluk "uyumlu" diye yazılmaz.
- Yerel deneme kodu, inceleme sırasında silinmez.
- Bulgu, dosya yolu ve beklenen düzeltmeyle yazılır. Üslup kısa tutulur.
- Birleştirme kararı takım kaptanına bırakılır.
