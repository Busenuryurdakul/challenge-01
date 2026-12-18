# DUP4 • İkinci mil ve rulman denemesi

İlk pilot ile aynı 12 test karesi ve 23 kutu kullanıldı. Dosyalar birebir karşılaştırıldı. Bu küçük test grubunun önceki sonuçları geliştirme sırasında biliniyordu. Yeni bir saha testi gerekiyor.

| Ölçüm | İlk pilot | İkinci pilot |
|---|---:|---:|
| mAP50 | %1,80 | %33,23 |
| mAP50–95 | %0,60 | %13,53 |
| Mil AP50 | %0 | %23,49 |
| Rulman AP50 | %3,59 | %42,98 |

%25 güven ve 0,50 IoU ile kare başına tahminler toplandığında 7 doğru rulman, 4 yanlış rulman, 9 kaçırılan rulman var. Milde 0 doğru, 1 yanlış ve 7 kaçırılan var. AP farklı güven eşiklerini kapsar. Montaj hatası ve O1 üzerinde çalışma ölçülmedi.

## Değişiklikler

YOLO11n, CPU, 320 piksel, AdamW, 30 tur. 26. turdan sonra son kayıtla devam edildi. Tekrarlayan çekimler azaltıldı. İlk doğrulama grubundaki 22 kare eğitime taşındı ve 10 yeni kare işaretlendi. Eğitimde 65 kare ve 108 kutu var. Yeni doğrulama için montaj_hatalari klasöründen 5 fotoğraf ve 9 kutu kullanıldı. Doğrulama puanları eski denemeyle karşılaştırılamaz. Sentetik kare eklenmedi. Etiketler yaklaşık ve ikinci bir uzman tarafından doğrulanmadı. Yedek kareler manifest.csv dosyasında listelenir ve bu pakete dahil değildir.

## Yerel kullanım

Python 3.13 ile paket klasöründe aşağıdaki komutları çalıştırın.

    python -m pip install -r requirements.txt
    python check.py
    python evaluate.py

train.py yeniden eğitim içindir. Başlangıç ağırlığı yolo11n.pt, çıktı üst dizindeki trial klasörüdür. evaluate.py paketin best.pt dosyasını ölçer. Bu model yalnız mil ve rulman içindir. Pul, segman ve kapak için doğrulanmış veri gerekir.

## V19 teslim kontrolü

Ekip deposunda beklenen beş sınıflı v19_best.onnx sağlanmadı. Bu paket V19 yerine kullanılamaz. Gerçek dosya temin edildiğinde aşağıdaki komut ekip deposunun kayıtlı SHA-256 özetini ve dosya boyutunu kontrol eder, eşleşirse yerel kopyaya kurar ve olcum/kontrol.py çalıştırır. GitHub'a gönderim yapmaz. Yanlış modelin reddedildiği sınandı. Doğru dosyayla kurulum henüz denenmedi.

    python install_v19.py /yol/v19_best.onnx /yol/challenge-01

## Ekip için dosyalar

DUP4-Pilot-2.zip içindeki corrected klasöründe çalışın. Bu daldaki train_pilot2.py ve check_pilot2.py aynı paketin train.py ve check.py dosyalarının kopyalarıdır. Yerel çalışma komutları paketteki adları kullanır. pilot2_results.json test çıktısıdır. Model ve görüntüler herkese açık depoda bulunmaz.

## Ek sınıflar için inceleme

12 gerçek karede 4 kilit pulu, 2 segman ve 6 yatak üst kapağı adayı işaretlendi. Bu adaylar model eğitiminde yeni sınıf olarak kullanılmadı. Her sınıf için yalnızca bir sahne var. Tırnaklı pulun ve yatak üst kapağının reçetedeki parçalarla eşleşmesi ile segman uçları kontrol edilmeli. Bağımsız doğrulama için farklı montaj kayıtları gerekiyor.
