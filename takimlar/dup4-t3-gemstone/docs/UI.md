# Operatör arayüzü

Ekran `ui/` altındadır. Statik HTML, CSS ve JavaScript'tir. Algoritma çalıştırmaz ve dört mesajın şemasını değiştirmez. Görünüm AssemblyVision fabrika düzenidir: açık tema varsayılandır, üst şeritteki Açık/Koyu düğmesi seçimi tarayıcıda `av-tema` anahtarıyla saklar. Sol menüde üç bölüm vardır: Genel bakış, Canlı denetim ve Sıkça sorulan sorular. Üç boyutlu demo ve sahte O1 bağlantısı yoktur. Halka, tam ve görünür parça sayısının karar kaydındaki parça sayısına oranıdır. Yüzde, ton, enerji veya kirlilik ölçümü yazılmaz.

Genel bakış sırasıyla fabrika girişini, altı iğneli istasyon haritasını, beş parça kartını, montaj görünümünü ve Nasıl çalışır adımlarını gösterir. Giriş, harita ve parça kartı görselleri temsilîdir; kayıttaki kare değildir ve üzerlerinde tespit kutusu yoktur. İstasyon metinleri yalnız bu ekranın yaptığını anlatır; O1 istasyonu FPS, gecikme ve kart durumunu ölçmez. Parça kartı seçilince montaj görünümündeki aynı satır vurgulanır; parça durumu üretilmez.

Canlı denetim dört adımdır. Görüntü ve tespit adımında görsel seçilir veya kameradan Çek ile kare alınır; Parça adayları listesi son kare analizinin güven puanını yazar, görülmeyen sınıf `—` kalır ve eksik sayılmaz. JSON indir yalnız son kare analizini indirir. Analiz adımında parça durumları, hata kodu, düzeltme planı, doğrulama, DAMA, ADG, özet ve algılanan parçalar vardır. Kayıtlar adımı yalnız yüklü mesajların oturum, karar noktası, kare ve zamanını listeler; tarayıcı geçmişi tutulmaz. Raporlar ve JSON adımında dosya yükleme, kaldırma ve ham JSON görüntüleme vardır. YOLO kutusunun yokluğu tek başına boş yuva kanıtı değildir. Bütünleşik aday sunucusu pul ve segman için referans, hizalama ve ardışık kare kanıtı üretebilir. Kanıt yetmezse yuva UNKNOWN kalır. Operatör doluluk kanıtı EMPTY verirse karar MISSING yazabilir. UNKNOWN ve örtülü parça eksik sayılmaz. E01–E04 düğmeleri yalnız bu kayıttaki kodu seçer; olmayan kod için senaryo üretilmez. Canlı denetimde Kareyi analiz et, seçilen kareyi bu bilgisayardaki modele gönderir. Sonuç tanınan parçadır. Görülmeyen parça eksik sayılmaz ve E01–E04 üretilmez. Denetimi başlat, ana uygulamanın yazdığı kaydı okur. FPS ve O1 için ölçüm kaydı yoktur. Menüde 3B montaj, hata analizi, düzeltme ve doğrulama, O1 performansı ve denetim geçmişi yoktur. Hata kodu, açıklama, plan ve doğrulama özeti canlı denetim ekranındadır. Sıkça sorulan sorular ayrı ekrandır ve beş başlık altında gruplanır. Genel bakışta Nasıl çalışır bölümü dört adımı anlatır: görüntü alma, tanıma, tespitleri inceleme ve kararı değerlendirme. Genel bakıştaki parça kontrolü beş parçayı listeler. Karar kaydı yoksa her satır `kayıt yok` yazar ve montaj durumu üretilmez. Görülmeyen, `UNKNOWN` veya örtülü parça eksik yazılmaz. Küçük parça görselleri temsilî render'dır; kayıttaki kare değildir.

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

`PLAN_FOUND` plan bulundu demektir. Uygulanmış düzeltme olarak gösterilmez. Recovery mesajı yoksa ekran `recovery_durum.json` içindeki nedeni yazar. Bu neden, yol bulunamadığı anlamına gelmez. `UNVERIFIED` kanıt yetersizliğidir. Temsilî `SUCCESS` gerçek montaj başarısı ve yarışma skoru değildir. Ürün sunucusunda canlı kayıt `cikarim_yapildi` yazmaz. Bütünleşik aday sunucusu gerçek zincir kaydında çıkarım yapıldığını bildirir.

Kısmi JSON okunmaz; ekrandaki son tutarlı kayıt durur. Oturum, karar noktası veya zaman sırası tutmuyorsa ekran kayıtları birleşik sonuç saymaz. Bağlantı kesilirse ve kayıt eskiyse bu durum yazılır. `expected.json` arayüze açılmaz.

Açma yöntemi `ui/README.md` içindedir.

## Denetim

Ekran yerel sunucuda açılır. Temsilî örnek, eksik Recovery, eksik doğrulama ve dar ekran ayrıca bakılır. Jüri ölçümü değildir. Python testleri algoritmayı ve kayıt akışını denetler; ekran onları değiştirmez.
