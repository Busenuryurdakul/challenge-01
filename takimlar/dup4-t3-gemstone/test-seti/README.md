# test-seti/

Bu klasör V1.3 bağımsız montaj değerlendirmesinin yeridir. Jüri `degerlendir.sh` bu yolu `TEST_SETI` olarak verir.

Beklenen düzen, fiziksel oturum toplandıktan sonra:

```text
test-seti/
  manifest.json
  session_001/
    frames/
    observations/
    expected.json
```

`expected.json` yalnız puanlamada okunur. Karar motoruna, Recovery'ye, Verify'a ve ekrana girmez.

`manifest.json` şu an `physical_data_collected: false` ve boş oturum listesi taşır. Bu halde `degerlendir.sh` `sonuc.json` yazmaz.

`kutu-test-seti/` içindeki 301 görüntü kutu F1 ölçümüdür. Karar noktası Micro F1 değildir ve gerçek montaj oturumu değildir. Sentetik görüntü bu klasöre gerçek montaj verisi olarak konmaz.
