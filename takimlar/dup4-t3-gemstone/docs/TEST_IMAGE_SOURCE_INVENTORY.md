# 301 test görüntüsü kaynak envanteri

`kutu-test-seti/` içindeki 301 görüntü ve 301 etiket bu envanterde sayıldı. Dosya özetleri `docs/test_image_inventory.json` içindedir. Bu belge paylaşım izni vermez. Yarışma skoru üretmez.

## Ölçülen durum

| Ölçü | Değer |
| --- | --- |
| Görüntü | 301 |
| Etiket | 301 |
| Yerel `training/v19/veri/images/test` SHA-256 eşleşmesi | 301 |
| `training/v19/envanter.csv` test satırı SHA-256 eşleşmesi | 301 |
| Paylaşım izni | doğrulanmadı |
| Kullanım | kutu F1. Sıralı montaj oturumu değil |

`training/v19/OKU.md` video paylaşım izinlerinin doğrulanmadığını yazar. Kaynak video adı, çekim tarihi ve yazılı izin belgesi bu depoda yoktur.

16 dosyanın kutu klasöründeki adı `p09_h00.png` … `p09_h15.png` biçimindedir. Yerel test klasörü ve CSV aynı içeriği `p09_H00.png` … `p09_H15.png` diye tutar. SHA-256 değerleri aynıdır.

Boyut dağılımı: 280 görüntü 320×320, 16 görüntü yaklaşık 313–314 piksel, 2 görüntü 608×1080, 2 görüntü 1280×720, 1 görüntü 1254×1254. `runtime.observe` 320×320 dışındaki karede durur.

`ui/gorsel/parca-seti.png` özeti `kutu-test-seti/goruntuler/yesil.png` ile aynıdır. `mil.png`, `rulman.png`, `pul.png`, `segman.png` ve `kapak.png` için kaynak kaydı yoktur.

Bu 301 görüntü `e884560` ile zaten yayımlanmıştır. Bu hazırlık onları silmedi. İzin doğrulanmadan yeni kopya veya yeni yayın yapılmaz.

## İzinli alternatif kaynaklar

301 görüntünün yerine geçecek, lisansı kapanmış hazır montaj seti bu depoda yoktur.

Kullanılabilecek yollar:

1. Takımın kendi sıralı montaj çekimi. Yazılı paylaşım izni, oturum klasörü, `frames/`, `observations/` ve puanlama için ayrı `expected.json` gerekir. Bu çekim henüz yoktur. `test-seti/manifest.json` `physical_data_collected: false` kalır.
2. `training/v19/KAYNAKLAR.txt` içindeki Wikimedia yardımcı fotoğrafları. Lisansları CC0, CC BY-SA veya kamu malı olarak listededir. YOLO etiketi yoktur. Bağımsız test veya 301’lik kutu setinin yerine konmaz.
3. Eğitim ve doğrulama görüntüleri yerelde durur. Paylaşım izni doğrulanmadığı için depoya konmaz.

Wikimedia kareleri ve sentetik kırpımlar gerçek montaj oturumu sayılmaz. Kutu F1 ile karar noktası Micro F1 ayrı kalır.
