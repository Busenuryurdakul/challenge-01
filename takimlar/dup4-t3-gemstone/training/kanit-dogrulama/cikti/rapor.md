# Montaj kanıtı ve karar zinciri

Gerçek sıralı montaj oturumu yoktur. Ölçüm 30 sentetik test oturumu ve 120 kare üzerindedir. Etiketler karar motoruna girmedi. Sonuç resmi Micro F1 ve fiziksel üretim doğrulaması değildir.

Sıfır Micro F1 nedeni: `observe()` görünür yuvada kutu yokken `bbox` null yazıyordu. Adapter bu satırı UNKNOWN yapıyordu. `parca_kaniti` boş VISIBLE yuvayı göremiyordu.

Düzeltme `src/vision/adapter.py` içindedir. VISIBLE ve bbox null boş yuva kanıtı olarak kalır. UNKNOWN, OCCLUDED, geçersiz kutu ve satır yokluğu UNKNOWN kalır. Tespit yokluğu tek başına eksik parça sayılmaz.

Üretim zincirinde operatör görünürlüğü yokken V19 ve V20 için UNKNOWN 1.0, UNVERIFIED 1.0, Micro F1 0, PLAN_FOUND 0 kaldı.

Temsilî reçete ve VISIBLE test kabulünde Micro F1: V19 0.193, V20 0.834. PLAN_FOUND: V19 20/50, V20 22/50. Verify SUCCESS: V19 0/12, V20 5/11. E04 CLOSE: V19 8/10, V20 10/10.

Kutu F1 değişmedi: V19 0.009, V20 0.971. Ürün modeli V19 olarak durur. V20 alınmadı.

Fiziksel boşluklar: kalibrasyon null, `gap_mm` null, üretim toleransı null, üretim reçetesi UNVERIFIED, `production_plan_allowed` false.
