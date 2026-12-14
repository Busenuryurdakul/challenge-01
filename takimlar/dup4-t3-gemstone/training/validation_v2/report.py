import json
from pathlib import Path
def load(f):return json.loads(Path(f+'.json').read_text())
m=load('metrics')
p=load('parity')
t=f"""# DUP4 • YOLO11n | V1.3 yerel deney raporu

Pilot ağırlıklarından 7 tur ek eğitim. 140 sentetik eğitim görüntüsü ve 280 türev, 20 doğrulama görüntüsü ve 40 türev. 320×320 giriş. En iyi doğrulama ağırlıkları ONNX opset 13 olarak aktarıldı. NMS model dışında. Ultralytics AGPL-3.0.

## Ölçüm kapsamı

İki test grubunda da aynı sentetik üretici kullanıldı. İkinci grup farklı tohumla üretildi. Aynı karelere farklı bozulmalar uygulandı. Eşik 0,50 ve IoU 0,50. Recall gerçek etiketlerden bulunanların oranı, FP yanlış tespit sayısıdır. Bunlar parça ölçümleridir. Takımın karar noktası Micro F1 değeri ve saha başarısı henüz ölçülmedi. 90° dönüş düzlemseldir. Örtme deneyi maske kullanır. Gerçek perspektif, parça çakışması ve metal yansıması ayrıca sınanmalı.

## Yerel CPU

40 yeni kare, 5 ısınma, disk okuma ve kamera hariç ONNX ve gözlem oluşturma. {m['fps']:.1f} FPS, ortalama {m['mean_ms']:.2f} ms, P95 {m['p95_ms']:.2f} ms, süreç tepe belleği {m['peak_MiB']:.1f} MiB. 10 karede PyTorch ile ONNX arasındaki en büyük ham koordinat farkı {p['max_px']:.6f} piksel, skor farkı {p['max_score']:.7f}.

"""
for group,title in [('original','İlk test'),('new','Yeni test')]:
 a,b=[load(n+'_'+group)['results'] for n in ['pilot','robust']]
 t+=f'## {title} • 40 kare\n\n|Koşul|Pilot recall|Yeni recall|Pilot FP|Yeni FP|Yeni TP / toplam|\n|---|---:|---:|---:|---:|---:|\n'
 for k,label in zip(['clean','blur','dark_45pct','glare','rotate90','occlusion'],['Temiz','Bulanık','Düşük ışık','Parlama','90°','Kısmi örtme']):
    x,y=a[k]['total'],b[k]['total']
    t+=f"|{label}|{x['recall']:.1%}|{y['recall']:.1%}|{x['fp']}|{y['fp']}|{y['tp']} / {y['tp']+y['fn']}|\n"
 t+='\n|Yeni model|Temiz recall|Bulanık recall|Bulanık precision|Bulanık TP / FP / FN|\n|---|---:|---:|---:|---:|\n'
 for k,y in b['blur'].items():
    t+=f"|{k}|{b['clean'][k]['recall']:.1%}|{y['recall']:.1%}|{y['tp']/max(1,y['tp']+y['fp']):.1%}|{y['tp']} / {y['fp']} / {y['fn']}|\n"
 t+='\n'
t+='''## Decision Engine için

observations.jsonl dosyasında her satır bir V1.3 gözlemi. T04 ve görünürlük temsili. 40 kare hem görünür hem bilinmeyen durumla sınandı. Kalibrasyon yokken gap_mm boş kalır. retry.py ilk kare dahil üç deneme yapar. Bu sınır prototip tercihidir. Kanıt eksikse manuel incelemeye yönlendirir. Montaj onayı vermez. Dokuz senaryo kontrolü kayıtlar üzerinde çalıştırıldı. Gerçek kamera döngüsü ve ekip karar motoruyla uçtan uca test bekliyor.

## Tekrar çalıştırma

Temiz bir dizinde Python 3.13 sanal ortamıyla aşağıdaki sırayı kullanın. Eğitim adımı yeni ağırlık üretir. Paketteki modeli sınamak için train.py satırını atlayın.

```bash
python3.13 -m pip install -r requirements.txt
python3.13 prepare.py
python3.13 train.py
bash test.sh
```

known_kernel deneysel geri yüklemedir ve uygulamada kullanılmaz. O1 üzerinde standart pip ortamını kurmayın. TI çalışma ortamında derleme, hızlandırıcı kullanımı, çevrimdışı çıkarım ve süre ölçümü henüz doğrulanmadı. Gerçek etiketler, fiziksel ölçek kontrolü ve oturum bazlı saha testi gerekiyor.
'''
Path('RAPOR.md').write_text(t)
with open('RAPOR.md','a') as f:
 f.write("""
## Gerçek veri geldiğinde

Oturumları ayırarak images ve labels altına train, val, test klasörlerini koyun. Sınıf sırası 0 shaft, 1 bearing, 2 washer, 3 circlip, 4 cover. Etiket satırları sınıf, normalize merkez x, merkez y, genişlik ve yükseklik içerir. Boş karede boş etiket dosyası gerekir. Aynı oturumu farklı gruplara bölmeyin. Denetleyici birebir kare tekrarlarını yakalar, benzer kareleri ve etiket doğruluğunu insan kontrol etmelidir.

```bash
export PYTHONPATH="$PWD/src:$PWD"
python3.13 real_train.py /veri/montaj
python3.13 real_train.py /veri/montaj --train
```

İkinci komut ayrı bir eğitim başlatır. Test grubunu model seçiminde kullanmayın.
""")
