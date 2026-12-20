# O1 test raporu

Kart bu makinede yoktur. Aşağıdaki paketlerin hiçbiri kartta ölçülmüş başarı taşımaz. TIDL derlemesi yoktur. Yerel CPU süresi O1 süresi değildir.

Eğitim kişisel bilgisayar, GPU veya bulutta yapılmış olabilir. Eğitim ortamı `docs/EGITIM_VE_KART.md` içindedir. Bu rapor yalnız kart çıkarımını ve hızlandırıcıyı değerlendirir. Eğitim süresi, eğitim GPU’su ve geliştirme CPU süresi buraya kart sonucu olarak yazılmaz.

## Paket karşılaştırması

| Paket | SHA256 öneki | Model | Karar motoru `tespit.py` | Not |
| --- | --- | --- | --- | --- |
| `DUP4_O1_V19_FINAL.zip` | `d847380cd166b0f5` | V19 `a83b130f5a8a6d92` | `d0714506be68f848` | Jüri arşivi. Korundu |
| `DUP4_O1_V20_ROI_ADAY.zip` | `bc3907118d8179f6` | V20 `9027b27b68c531c2` | `bada908c4fa7f702` | Sabit ROI adayı |
| `DUP4_O1_V20_ROI_ADAY_V2.zip` | `642b995408a80b45` | V20 `9027b27b68c531c2` | `bada908c4fa7f702` | Aynı model ve aynı karar dosyası, ayrı arşiv |
| `DUP4_O1_V20_OTURUM.zip` | `6e971296fdedf219` | V20 `9027b27b68c531c2` | `bada908c4fa7f702` | Oturum paketi |
| `yedek/DUP4_O1_V21_CANDIDATE.zip` | `cd5daf5e7eef656b` | V21 `9153252f988aff39` | `bada908c4fa7f702` | Önceki V21 adayı |
| `yedek/DUP4_O1_V21_TESLIM_ADAY.zip` | `800b9a1c83296d47` | V21 `9153252f988aff39` | `bada908c4fa7f702` | Güncel arayüz ve gözlem talebi. Öncekilerin yerine geçmez |

Güncel karar dosyası önceki V21 adayıyla aynı özeti taşır. Bu teslimde karar kuralı değişmedi. Değişen kısım gözlem talebinin arayüze bağlanmasıdır.

## Kartta bekleyenler

- O1 üzerinde çıkarım
- Kamera kaydı
- TIDL derlemesi ve katman yerleşimi
- Hızlandırıcılı ve yalnız CPU karşılaştırması
- FPS, P95, RAM
- Resmî `sonuc.json`

Üretim reçetesi `UNVERIFIED` kalır.
