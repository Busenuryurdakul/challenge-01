# Operatör arayüzü

Ekran `ui/` altındadır. Statik HTML, CSS ve JavaScript'tir. Algoritma çalıştırmaz ve dört mesajın şemasını değiştirmez. Görünüm, koyu cam bir fabrika panosudur. Halka, tam ve görünür parça sayısının karar kaydındaki parça sayısına oranıdır. Yüzde, ton, enerji veya kirlilik ölçümü yazılmaz. Genel bakışta kamera ortadadır; canlı denetimde aynı kare o ekrana taşınır. Karar, düzeltme ve kayıtlar ayrı ekranlardır. FPS ve O1 için ölçüm kaydı yoktur.

Kayıtlar üç yoldan gelir:

- Canlı izleme, ana uygulamanın `oturum/karar_noktasi/` altındaki JSON kayıtlarını `src/ui_server.py` üzerinden okur. Sunucu yalnız `127.0.0.1` adresindedir.
- Temsilî düğme, `examples/` altındaki dört örneği ve `configs/assembly_recipe.json` reçetesini okur. Bu düğme canlı izlemeyi durdurur.
- Dosya seçiciler, operatörün seçtiği Observation, Decision, Recovery, Verification ve reçete dosyasını okur. Elle yükleme canlı izlemeyi durdurur.

Boş alan boş kalır. Ölçü, kutu, risk, hata, plan veya doğrulama uydurulmaz. Kayıtlardaki oturum veya karar noktası farklıysa ekran bunu gösterir ve birleştirmez.

| Bileşen | Okuduğu yer |
| --- | --- |
| Kamera alanı | Observation `image` ve `bbox`. Dosya yolu varsa kutu o görüntünün üzerindedir. Yol yoksa parça seti fotoğrafı gösterilir ve kutu çizilmez; bu fotoğraf kayıttaki kare değildir. |
| Algılanan parçalar | Observation `parts` |
| Montaj durumları | Decision `parts`. `UNKNOWN` ve örtülü parça doğrulanmış sayılmaz. |
| Predict | Decision `risk` ve `blocked_actions` |
| Detect | Decision `error_codes` ve `findings` |
| DAMA | `dama.json` oturum geçmişi |
| ADG | `adg.json` kenarları ve beklenen parçalar |
| MCRA planı | Recovery `status`, `target_state`, `addressed_error_codes` |
| Sıralı işlemler | Recovery `ordered_actions` ve `operation_count` |
| Verify | Verification `result`, `unresolved_errors`, `new_observation_ids` |
| Oturum | Dört mesajın `session_id`, `decision_point_id`, `timestamp_ms` |
| Reçete | `verification` ve `production_plan_allowed` |
| Bağlantı | Hangi kaydın yüklü olduğu. O1, FPS ve gecikme ölçümü bu ekranda yoktur. |

`PLAN_FOUND` plan bulundu demektir. Uygulanmış düzeltme olarak gösterilmez. Recovery mesajı yoksa ekran `recovery_durum.json` içindeki nedeni yazar. Bu neden, yol bulunamadığı anlamına gelmez. `UNVERIFIED` kanıt yetersizliğidir. Temsilî `SUCCESS` gerçek montaj başarısı ve yarışma skoru değildir. Canlı kayıtta `cikarim_yapildi` yoktur.

Kısmi JSON okunmaz; ekrandaki son tutarlı kayıt durur. Oturum, karar noktası veya zaman sırası tutmuyorsa ekran kayıtları birleşik sonuç saymaz. Bağlantı kesilirse ve kayıt eskiyse bu durum yazılır. `expected.json` arayüze açılmaz.

Açma yöntemi `ui/README.md` içindedir.

## Denetim

Ekran yerel sunucuda açılır. Temsilî örnek, eksik Recovery, eksik doğrulama ve dar ekran ayrıca bakılır. Jüri ölçümü değildir. Python testleri algoritmayı ve kayıt akışını denetler; ekran onları değiştirmez.
