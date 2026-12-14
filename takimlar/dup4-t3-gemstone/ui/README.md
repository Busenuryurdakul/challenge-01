# Operatör ekranı

Statik HTML, CSS ve JavaScript. Karar, plan veya doğrulama üretmez. Harici kütüphane ve ağ bağlantısı gerekmez.

## Açma

Takım klasöründen:

```bash
py -3 -m http.server 8765
```

Tarayıcıda `http://127.0.0.1:8765/ui/` adresini açın. **Temsilî örnekleri yükle** düğmesi `examples/` ve `configs/assembly_recipe.json` dosyalarını okur. Bu dosyalar değiştirilmez.

Dosya seçiciler, aynı dört mesajı ve reçeteyi elle yükler. `file://` ile açıldığında örnek düğmesi klasörü okuyamaz; dosya seçici kullanılır.

## Ayrım

Gözlem kaynağı `representative` ise ekran temsilî çalışmadır. `camera` kaynağı, üretim reçetesi ve `VERIFIED` durumu birlikte yoksa gerçek montaj başarısı yazılmaz. `PLAN_FOUND` uygulanmış düzeltme değildir. Recovery kaydı yoksa arama sınırı iddiası üretilmez.

Micro F1 bu ekranda hesaplanmaz.
