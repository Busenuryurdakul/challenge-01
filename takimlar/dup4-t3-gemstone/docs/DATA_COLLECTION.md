# Veri toplama planı

Fiziksel redüktör alt montajı henüz görüntülenmemiştir. Bu belge çekim planıdır. Ölçülmüş ışık, milimetre veya skor içermez.

Tek kamera ve tek alt montaj kullanılır. Eğitim girişi sonradan 320×320 olur. Çekim dosyası daha yüksek çözünürlükte kalabilir; küçültme eğitim adımına bırakılır. Bu adım henüz başlatılmaz.

Kişisel yüz ve kimlik görüntüsü alınmaz.

## İki ayrı çekim

Eğitim oturumları ile bağımsız sıralı test oturumları aynı klasöre konmaz.

Eğitim oturumları `training/dataset` ayrımına girer. Amaç, parça kutusunu beş sınıf için çeşitlendirmektir. Bir oturumun bütün kareleri train, validation veya test gruplarından yalnız birine gider.

Bağımsız test, montajın başından kapanışına kadar akan oturumlardır. Kareler `test-seti/session_XXX/frames/` altına zaman sırasıyla konur. Karar noktalarının beklenen hata kodları yalnız `expected.json` içine yazılır. Bu dosya çıkarım klasörüne, Decision, Recover veya Verify koduna kopyalanmaz.

Eski `test-seti/goruntuler/` kare ve daire denemesi bu planın parçası değildir.

## Eğitim çeşitliliği

Her parça için ayrı çekim turu açılır. Aynı oturum kimliği, aynı kurulumun kesintisiz kaydıdır.

- Açılar: düz bakış, hafif üst, sol ve sağ üç çeyrek. Kamera montaj sırasında sabit kalır; açı turları ayrı oturumlardır.
- Işık: dağınık aydınlık, tek yandan gölge, loş ortam. Işık değeri uydurulmaz; koşul adı çekim notuna yazılır.
- Aşamalar: boş yatak, mil, rulman, pul, segman, kapak. Her aşama kendi karesinde etiketlenebilir.
- Eksik parça: pul yok, segman yok, kapak yok. Eksiklik YOLO sınıfı değil, kutunun olmamasıdır.
- Kısmi montaj: rulman yuvaya tam oturmamış. Görüntüde rulman kutusu vardır. `PARTIAL` etiket satırına yazılmaz.
- Sıra ihlali: puldan önce segman, kapak erken kapanmış. İhlal eğitim etiketinin sınıfı değildir. Bağımsız testte E03 yalnız `expected.json` içindedir.
- Örtülme: el, kapak veya komşu parça segmanı veya pulu kapatır. Örtülü parça için kutu uydurulmaz. Görünmüyorsa etiket satırı yazılmaz.

Her etiket dosyası görüntü ile aynı addadır. Satırda yalnız görünen parçanın sınıfı ve normalize kutu vardır.

## Bağımsız test oturumu

Her oturum tek yönlü bir montaj denemesidir. Kareler kronolojiktir. Karar noktası zamanı bir önceki noktadan büyük olmalıdır.

En az iki oturum planlanır: `session_001` ve `session_002`. Biri hatasız kapanışa gider. Diğeri eksik pul, kısmi rulman, sıra ihlali ve erken kapama adımlarını ayrı karar noktalarında taşır. Bu dağılım plan cümlesidir; görüntüler çekilmeden `expected.json` doldurulmaz.

`manifest.json` fiziksel veri geldikten sonra `physical_data_collected: true` olur ve oturum kimliklerini sayar. Toplanmadan önce bu dosya skor üretmek için yazılmaz.

Oturum klasörü:

```
test-seti/session_001/
  frames/T01.jpg, T02.jpg, ...
  olaylar.json     (isteğe bağlı, çıkarım girdisi)
  expected.json    (yalnız puanlama)
```

`olaylar.json` yoksa her kare ad sırasıyla bir `OBSERVE` karar noktasıdır. Karar noktası kimliği dosya adının köküdür (`T01.jpg` için `T01`), zaman 1000 ms aralıklıdır. Bu durumda operatör görünürlüğü yoktur ve parçalar `UNKNOWN` kalır; E01 yazılmaz.

Kutusu çıkmayan yuva yalnız `occupancy` içinde `EMPTY` kanıtı varsa `VISIBLE` kalır (`src/vision/yuva_kaniti.py`). Kanıt yoksa yuva `UNKNOWN` olur ve E01 yazılmaz. Otomatik doluluk kanıtı `aday/yuva_otomatik.py` içinde adaydır ve jüri zincirine bağlı değildir.

Doluluk insan doğrulamalı kanıttır. Operatör yuvayı gözle kontrol eder ve karar noktasına `"occupancy_source": "human"` yazar. Bu işaret yoksa veya başka bir değer taşıyorsa (`otomatik`, `yuva_otomatik` gibi) `occupancy` görüntü katmanına verilmez; kutusuz yuva `UNKNOWN` kalır ve E01 yazılmaz (`src/evaluation/oturum_cikarim.py`). Eksik kanıttan E01 üretilmez.

`calistir_v13.py` her doluluk kaydını ve D deneyindeki her E01 bulgusunu `rapor.json` içinde `e01_kanit` altında yazar. `doluluk[].kullanildi` kaydın görüntü katmanına verilip verilmediğini gösterir. `e01[].kanit` değeri `insan_dogrulamali_bos_yuva` ise E01 aynı karar noktasındaki insan doğrulamalı `EMPTY` kaydına dayanır; `insan_kaniti_yok` ise E01 o noktadaki doluluk kaydına dayanmaz ve elle incelenir.

Operatör olayı ve görünürlüğü `olaylar.json` ile verilir. Bu dosya hata kodu taşımaz; taşırsa değerlendirme `gercek_cevap_sizintisi` ile durur.

```json
{
  "decision_points": [
    {
      "decision_point_id": "T01",
      "frame": "T01.jpg",
      "timestamp_ms": 1000,
      "event_type": "INSTALL",
      "visibility": {"S1": "VISIBLE", "B1": "VISIBLE", "W1": "VISIBLE", "C1": "VISIBLE", "K1": "UNKNOWN"},
      "occupancy": {"W1": "EMPTY"},
      "occupancy_source": "human"
    }
  ]
}
```

`expected.json` aynı `decision_point_id` değerlerini ve her nokta için `frame_id` ile `error_codes` alanlarını taşır.

A–D deneyleri aynı oturumları ve aynı karar noktalarını kullanır. Micro F1 hesabı değişmez.
