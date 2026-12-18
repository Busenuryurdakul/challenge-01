# DUP4 • Mil ve rulman pilot testi

YOLO11n, 320 × 320, CPU, 24 tur. 392 farklı gerçek kaynak karesinden 84 eğitim, 22 doğrulama ve 12 test karesi seçildi. Etiketsiz 274 kare kullanılmadı. Test grubu ayrı bir redüktör sahnesinden alınan 12 benzer karede 23 kutu içeriyor. Yaklaşık kutular ikinci bir kişi tarafından doğrulanmadı.

**Test mAP50 0.0180 ve mAP50–95 0.0060.** Bu sonuç saha kullanımı için yetersiz. Model, eğitimde ağırlıklı olarak görülen büyük yatay mil sahnesinden farklı bir düzeneğe genelleme yapamadı.

| Sınıf | Doğru tespit | Yanlış tespit | Kaçırılan | AP50 |
|---|---:|---:|---:|---:|
| Mil | 0 | 1 | 7 | 0.000 |
| Rulman | 0 | 0 | 16 | 0.036 |

Sayılar güven eşiği 0,25 ve eşleşme IoU eşiği 0,50 ile hesaplandı. AP için Ultralytics doğrulayıcısının güven eğrisi kullanıldı. Bu değerler montaj kararı F1 puanı değildir. Pul, segman, kapak ve O1 donanımı test edilmedi. V19 değişmedi.

## Tekrar ölçüm

Yerel pilot paketi ve Python 3.13 ile ultralytics 8.3.200, torch 2.7.1 ve torchvision 0.22.1 gerekir. Paket içinde best.pt, data.yaml, images/test ve labels/test bulunur. Görseller ve ağırlıklar depoya eklenmedi.

    python evaluate_pilot.py /yerel/pilot

Model SHA-256 özeti `71966a0589b6bded614dd408f225047c948e375f38f913a75bc693f119168d9a`.

GitHub Actions takım klasörü yapısını kontrol eder. Buradaki ölçüm yerel olarak yapıldı. Bir sonraki eğitim için farklı açılardan küçük ve dikey mil örnekleri, ayrı rulman görünümleri ve ekip tarafından doğrulanmış kutular gerekiyor.
