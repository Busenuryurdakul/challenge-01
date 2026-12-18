# Rulman kanıtı ve veri güvenilirliği (18 Aralık 2026)

## Kapsam ve bulunan asıl engel

Bu çalışma feature/full-integration tabanındadır. Ürün ağırlığı bu dalda V19 best'tir; V3 sentetik sonuçları güncel ürün sonucu değildir. V19 raporunda aynı iki rulmanın tek geçişte kaçtığı yazmaktadır. Ağırlık dağıtım koşulları nedeniyle repo içinde değildir; ağırlık değiştirilmedi, yeni model eğitilmedi.

`src/decision/tespit.py` içindeki `parca_kaniti()` tüm girdiler için UNKNOWN, var=false, yok=false dönüşü yapan bir iskelettir. Yalnız YOLO eğitimini iyileştirmek bunu çözmez. Karar motoru ve mekanik reçete ayrı ekip işidir; bu dal o dosyaları değiştirmez. Gerçek tolerans ve reçete doğrulaması olmadan FULL/PARTIAL onayı verilmemelidir.

## Görüntü katmanındaki değişiklik

- Görünürlük kanıtı, nesne güveni ve ölçüm ayrı tutulur. Operatör görünürlüğü yoksa UNKNOWN korunur; kutu bulunması otomatik görünürlük veya montaj onayı değildir.
- Geçersiz ROI, hatalı kutu, zayıf güven, aynı yuvada birden çok aday ve ROI dışında aday ayrı tanı nedenleridir. Kalibrasyon gereksinimi ve ölçülemeyen boşluk ayrı ayrı kaydedilir. Kalibrasyon geçersiz/yok ise gap_mm null.
- Gerçekten görünür olarak bildirilmiş bir bölgede aday yoksa bbox ve confidence null, visibility VISIBLE kalır; adaptör bu kanıtı kaybetmez. Bu tek başına montaj hatası ya da kesin fiziksel eksiklik kanıtı değildir. OCCLUDED, UNKNOWN ve hatalı kutular eksik diye değiştirilmez.
- `--bearing-roi-retry` seçeneği (varsayılan kapalı) yalnız operatör B1 bölgesini VISIBLE bildirdiğinde, özel ROI tanımlandığında ve ilk geçişte rulman adayı bulunmadığında ek bir kırpım çıkarımı dener. Güven eşiği düşürülmez; birden çok aday veya zayıf güven yeniden UNKNOWN kalır. Ek geçiş V19 ağırlığıyla sahada sınanmadan üretimde açılmamalıdır. Ek işlem süresi ölçülmelidir.
- Runtime JSONL içine `diagnostics` ve `bearing_roi_retry` kaydı eklenir. Observation şeması (V1.3) değişmez. Bu JSONL ham tanı kaydıdır, jüri metrik girdisi değildir. Görüntü yolunu ve operatör olayını bağımsız tutun.

Takım dizininden, yerel V19 best ağırlığı ve doğrulanmış kamera ayarı olduğunda:

```bash
PYTHONPATH=src python -m vision.runtime montaj.mp4 --model model/v19_best.onnx --config configs/vision.json --events gozlem_olaylari.jsonl --out gozlem_tani.jsonl
```

Olay dosyası zaman damgalı gerçek kayda ait operatör olaylarıdır. Örnek biçim (temsilî; fiziksel kanıt değildir):

```json
{"frame_id":0,"event_type":"OBSERVE","visibility":{"B1":"VISIBLE"}}
```

Canlı video için görünürlük kaynağı gerçek sistemden bağlanmalıdır; kayıtlı olayları canlı kameraya tekrar uygulamayın. B1 ROI ve fiziksel ölçek ölçülmeden örnek sınırlar değiştirilmemiştir. İkinci geçişi karşılaştırmak için aynı doğrulama kareleriyle komuta `--bearing-roi-retry` ekleyip ayrı bir JSONL yazın. Test verisini eşik veya model seçimine dahil etmeyin.

## Veri denetimi ve gerçek arşiv sonucu

`training/dataset/audit_images.py` bir CSV envanterini yerelde denetler; görüntü dosyası ve çözümlenmiş piksel SHA-256, güvenilir kaynak alanları, manuel YOLO etiket kontrolü, çekim/kaynak bazlı split sızıntısı, görsel dHash benzerliğini ve etiketli sınıf dağılımını raporlar. Benzerlik uyarısı insan incelemesi gerektirir; otomatik silme veya fiziksel doğruluk iddiası yoktur. Pillow eğitim bilgisayarında gerekir, O1 çalışma bağımlılıklarına eklenmez. CSV şablonu `training/dataset/audit_manifest_template.csv` içindedir. Her source_record bağımsız video/çekim kimliği olmalıdır. approved_yolo durumuna ancak ekip gerçek kaynak ve lisansı değerlendirip etiketleri doğruladıktan sonra geçilir. external_reference_only satırları eğitim/teste alınmaz.

Referans arşivinde (ekip incelemesi için):

| Ölçüm | Sonuç |
|---|---:|
| Görsel / SHA-256 uyumu | 307/307 |
| Benzersiz dosya / çözümlenmiş piksel | 307/307 |
| Bağımsız kaynak çekimi | 6 |
| Eğitim/test onaylı görsel | 0 |
| RoCo çekimleri | 300 (5 kayıt) |
| HARTU TOFAŞ | 7 (1 kayıt) |

TOFAŞ kare çiftlerinin 21/21'i dHash Hamming mesafesi ≤4 ile yakın; RoCo oturum içi yakın çift sayıları 154, 424, 404, 199, 146. Bu çift sayıları kopya görüntü sayısı değildir. Ayrıca ayrı TOFAŞ ZIP'inin 7 görüntüsü 307'lik paketteki kırpımlarla aynı kaynak kareleridir. 10 JPG'lik montaj_hatalari arşivi kaynak ve insan onaylı etiket içermiyor. Arşivler, model dosyası veya kaynak görseller bu dala yüklenmedi.

CSV ve yerel dosyaları hazırladıktan sonra:

```bash
python training/dataset/audit_images.py /veri/duzenek /veri/duzenek/manifest.csv --out audit.json
```

Referans setinde araç 2 çıkış kodu ve ready_for_human_review=false verdi: kaynak/dosya denetimi başarılı, eğitim/test ayrımı ve etiket kanıtı yok. Audit sonucu resmi Micro F1 değildir.

Çeşitlilik için gerçek redüktör üzerinde farklı bağımsız oturumlarda normal/eksik/kısmi rulman, eksik pul/segman, kapak öncesi/sonrası, farklı açı ve mesafe, düşük ışık/parlama, örtülme ve farklı arka plan çekilmeli. Her çekime session, scenario, lighting, view yazılmalı. Kutular manuel kontrol edilmeli; E01–E04 karar etiketleri yalnız bağımsız sıralı değerlendirme setinde saklanmalı. Aynı video ve artırılmış/kırpılmış türevler farklı split'lere dağıtılmamalı.

## Yerel denetim

```bash
python tests/test_bearing_evidence.py
python tests/test_vision_adapter.py
python tests/test_dataset_audit.py
python -m py_compile src/vision/runtime.py src/vision/adapter.py src/vision/evidence.py training/dataset/audit_images.py
```

4 rulman kanıtı test grubu, mevcut adaptör testi ve 2 veri güvenilirliği test grubu geçti. 307 arşiv denetimi tamamlandı. Gerçek OpenCV/ONNX çıkarımı, ROI ek geçişi, fiziksel kamera, V19 duyarlılığı, TIDL ve uçtan uca karar Micro F1 bu ortamda ölçülmedi. Kaptan entegrasyonundan önce karar motoru kanıt işlevi, mekanik reçete, kamera kalibrasyonu ve bağımsız gerçek test gereklidir.
