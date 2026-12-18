# O1 CPU test adımları

Bu liste kartta yapılacak CPU işini ayırır. Bu makinede yeni kart oturumu yoktur.
Komutların bu belgede durması FPS, P95, RAM veya fiziksel başarı değildir.

1. Paketi karta kopyala. `.onnx` / `.pt` bu pakette yoktur.
2. `source /opt/t3-edgeai-env` yalnız kartta.
3. `python3 dogrula.py` paket içeriğini ve kapıları kontrol eder.
4. Model kapısı dosya yokken `model_yok` vermelidir.
5. Yerel aday ağırlık ayrıca ve lisans kararıyla karta alınırsa yol `training/v20-aday/cikti/v20_aday_best.onnx` olur. Bu depo o dosyayı yayımlamaz.
6. CPU çıkarımı `CPUExecutionProvider` ile denenir. TIDL bu adımda açılmaz.
7. `configs/v20_aday.json` aday ayarıdır. `configs/vision.json` ürün ayarı olarak kalır.
8. `configs/assembly_recipe.json` UNVERIFIED kalır. Üretim planı kurulmaz.
9. Kalibrasyon yokken `gap_mm` null kalır.
10. Ölçülen FPS, P95 ve RAM ayrı karta yazılır. Bu dosya sayı taşımaz.
