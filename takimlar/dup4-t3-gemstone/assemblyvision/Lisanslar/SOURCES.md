# Pilot 16 veri kaynakları

* [Mechanical Parts Dataset 2022](https://doi.org/10.5281/zenodo.7504801), Mübarek Mazhar Çakır, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Kaynak arşivdeki rulman sınıfı 1 numaralı sınıfa eşlendi. Dişli içeren yedi kare arka plan örneği oldu. Orijinal veri bölümleri korundu. Kaynak farklı internet sitelerinden görseller içeriyor. Kaynağın beyanı tek tek görsellerin haklarının kontrol edildiği anlamına gelmez.
* [Bolts & Washers](https://www.kaggle.com/datasets/ahmedmohamedab/bolts-and-washers), Ahmed Mohamed. Önceki pilotun kırpılmış eğitim görüntüleri ve yerel proje kareleri korundu. Eğitim arşivi kişisel kullanım içindir.

## Wikimedia Commons

Aşağıdaki görsellerin küçük kopyaları JPEG olarak kaydedildi. Kutular elle eklendi. Her görsel kendi lisansını korur.

* [wiki3](https://commons.wikimedia.org/wiki/File:Honda_CBR600RR_teardown_2015-10-19_13.53.05.jpg) · Spheroidite · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0)
* [wiki12](https://commons.wikimedia.org/wiki/File:Burnt_washer.JPG) · Connor.delaney6 · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0)
* [wiki19](https://commons.wikimedia.org/wiki/File:Delta_(Dacromet).jpg) · Рыбин ВВ · Public domain
* [wiki30](https://commons.wikimedia.org/wiki/File:Hira.jpg) · 在原ヶ谷戸 · [CC BY-SA 3.0](http://creativecommons.org/licenses/by-sa/3.0/)
* [wiki32](https://commons.wikimedia.org/wiki/File:Kikuza.jpg) · 在原ヶ谷戸 · [CC BY-SA 3.0](http://creativecommons.org/licenses/by-sa/3.0/)
* [wiki41](https://commons.wikimedia.org/wiki/File:Ringen.jpg) · M.Minderhoud · [CC BY-SA 3.0](http://creativecommons.org/licenses/by-sa/3.0/)
* [wiki8](https://commons.wikimedia.org/wiki/File:%22sealing%22_washers_(100757402).jpg) · Andy / Andrew Fogg from near Cambridge, UK · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0)
* [wiki0](https://commons.wikimedia.org/wiki/File:Circlip_Holding_a_Slide_(50940195553).jpg) · Tero Karppinen from Finland · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0)
* [wiki1](https://commons.wikimedia.org/wiki/File:Garrard_Circlips_(11885527126).jpg) · Jacques from Cape Town, South Africa · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0)
* [wiki7](https://commons.wikimedia.org/wiki/File:%D0%A1%D1%82%D0%BE%D0%BF%D0%BE%D1%80%D0%BD%D1%8B%D0%B5_%D0%BA%D0%BE%D0%BB%D1%8C%D1%86%D0%B0.jpg) · Pkdz · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0)

## Pilot 17

DUP4 arşivinden 14 ek eğitim karesi kullanıldı. İki kare arka plan örneğidir. İkinci aşama, torchvision MobileNetV3 Small özellikleri ile altı sınıflı bir doğrulayıcı kullanır. [Ön eğitim ağırlıkları](https://download.pytorch.org/models/mobilenet_v3_small-047dcff4.pth) ve torchvision kodu için VISION-LICENSE.txt dosyasına bakın.

Pilot 18 için kullanıcı tarafından sağlanan DUP4 Görsel 5 ve 6 arşivlerindeki tekrarlar ayrılarak 49 kare eklendi.


## Pilot 23

Pilot 18 eğitim verilerinden 150 mil veya rulman karesi 90 derece döndürüldü. p23.onnx bu genişletilmiş veriyle eğitildi.

## Pilot 25

context.onnx için Pilot 17 ile aynı MobileNetV3 Small özellikleri ve DUP4 Görsel 6 dahil 263 eğitim görüntüsü kullanıldı.
