# Operatör arayüzü

Ekran `ui/` altındadır. Statik HTML, CSS ve JavaScript'tir. Algoritma çalıştırmaz ve dört mesajın şemasını değiştirmez.

Kayıtlar iki yoldan gelir:

- Temsilî düğme, `examples/` altındaki dört örneği ve `configs/assembly_recipe.json` reçetesini okur.
- Dosya seçiciler, operatörün seçtiği Observation, Decision, Recovery, Verification ve reçete dosyasını okur.

Boş alan boş kalır. Ölçü, kutu, risk, hata, plan veya doğrulama uydurulmaz. Kayıtlardaki oturum veya karar noktası farklıysa ekran bunu gösterir ve birleştirmez.

| Bileşen | Okuduğu yer |
| --- | --- |
| Kamera alanı | Observation `image` ve `bbox`. Dosya yolu yoksa görüntü dosyası yok yazılır. |
| Algılanan parçalar | Observation `parts` |
| Montaj durumları | Decision `parts`. `UNKNOWN` ve örtülü parça doğrulanmış sayılmaz. |
| Predict | Decision `risk` ve `blocked_actions` |
| Detect | Decision `error_codes` ve `findings` |
| MCRA planı | Recovery `status`, `target_state`, `addressed_error_codes` |
| Sıralı işlemler | Recovery `ordered_actions` ve `operation_count` |
| Verify | Verification `result`, `unresolved_errors`, `new_observation_ids` |
| Oturum | Dört mesajın `session_id`, `decision_point_id`, `timestamp_ms` |
| Reçete | `verification` ve `production_plan_allowed` |
| Bağlantı | Hangi kaydın yüklü olduğu. O1 bağlantı kaydı bu ekranda yoktur. |

`PLAN_FOUND` plan bulundu demektir. Uygulanmış düzeltme olarak gösterilmez. Recovery mesajı yoksa, bunun yol bulunamadığı veya arama sınırına ulaşıldığı anlamına gelmediği yazılır. `UNVERIFIED` kanıt yetersizliğidir. Temsilî `SUCCESS` gerçek montaj başarısı ve yarışma skoru değildir.

Açma yöntemi `ui/README.md` içindedir.

## Denetim

Ekran yerel sunucuda açılır. Temsilî örnek, eksik Recovery, eksik doğrulama ve dar ekran ayrıca bakılır. Jüri ölçümü değildir. Yedi Python test grubu algoritmayı denetler; ekran onları değiştirmez.
