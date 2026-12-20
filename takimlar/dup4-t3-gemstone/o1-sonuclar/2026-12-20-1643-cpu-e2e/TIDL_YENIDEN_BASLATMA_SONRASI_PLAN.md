# TIDL/C7x: yeniden başlatma sonrası doğrulama planı

Durum (20 Aralık 2026, o1-02): TIDL doğrulanmadı. `tidl_aktif` false kalır. Teslim TIDL'e bağlı değildir; ürün yolu V19 CPU'dur.

Bu oturumda reboot, ek remoteproc ve IPC denemesi yapılmadı. Kart rezervasyonu 16:54 civarında bitti; kart erişilemez.

## Korunan kanıtlar (PC, repo içi)

| Klasör | İçerik | Arşiv SHA-256 |
|---|---|---|
| `o1-sonuclar/2026-12-20-1610-tidl/` | PC derleme logları, kart TIDL adım logları, zoo baz ölçümü | kart arşivi `680af275…` (`tidl_ozet.json`) |
| `o1-sonuclar/2026-12-20-1630-c7x-kurtarma/` | remoteproc1 logu, tam dmesg, IPC çıktıları | `49ffef51afa53c16364fe1758ae268abfc30485f189ca1ee48b9e63994350749` |

Ağırlık ve artifact dosyaları repo dışındadır: `C:\Users\MOSTER\tidl-derleme-2026-12-20\`. Bu klasör silinmez.

Bilinen durum:

- 14:23: TI zoo modeli (yolox-nano, 11_00_00_00 araçları) C7x_1'de çalıştı. 283/283 düğüm, p95 10.17 ms, CPU 332 ms.
- 15:28: V19 `artifacts_v19_8bit_bas16` (11_00_06_00 araçları, 16-bit baş çıkışı) C7x_1'de takıldı.
- 16:04: aynı artifact C7x_2'de ilk `TIDL_subgraphRtInvoke` çağrısında takıldı.
- 16:30: remoteproc1 stop -105 ile reddedildi. İki IPC test süreci D durumunda kaldı.
- CPU yolu her olaydan sonra sağlam kaldı (16:10, 16:31, 16:52).

## Ön koşul

Yeni rezervasyon ve temiz açılış. Kart sağlayıcı tarafından yeniden başlatılmamışsa bu plan uygulanmaz; önce kullanıcıya sorulur.

## Adımlar

Her adım yeni tarihli klasöre yazar. Bir adım başarısızsa sonraki adıma geçilmez; log alınır ve durulur. Takılma halinde reboot, remoteproc veya IPC denemesi yapılmaz.

1. Salt okunur durum. Komutlar: `uptime`, `cat /sys/class/remoteproc/remoteproc*/state`, `dmesg | grep -iE "rproc|mbox|rpmsg|c7x"`, `ps -eo pid,stat,cmd | awk '$2 ~ /D/'`. Beklenen: uptime yeni, D süreci yok, remoteproc0/1 `running`, mailbox -105 satırı yok.
2. CPU taban. `o1_cpu_saglik_20.py` ile 1 görüntü çalıştırılır. Beklenen: 4 tespit, `CPUExecutionProvider`.
3. Zoo sağlık, yalnız C7x_2 (`core_number=2`), `timeout 120`. Beklenen: 283/283 düğüm ve sonuç. Başarısızsa durulur; V19 denenmez.
4. V19 aday 2: `artifacts_v19_8bit_t110000` (11_00_00_00 araçları, saf 8-bit, 293/320 düğüm, 2 alt graf). Koşullar: tek çekirdek (`core_number=2`), `debug_level=1`, `timeout 120`, tek görüntü. Aktarımdan önce artifact SHA-256 karşılaştırılır. `artifacts_v19_8bit_bas16` bir daha çalıştırılmaz.
5. Takılma olursa ilk invoke'tan sonra 120 s beklenir. Süreç `timeout` ile kapanmazsa yalnız log ve `dmesg` alınır. Kart o oturumda TIDL için kapatılmış sayılır.
6. Tek görüntü geçerse 40 görüntülük karşılaştırma `o1_tidl_karsilastir_20.py` ile yapılır: CPU ve TIDL kutu F1, kutu IoU farkı, p95 gecikme. Ardından 301 görüntü.
7. Kabul ölçütü: TIDL kutu F1, CPU F1'den en çok 0.01 düşük; 301 görüntüde takılma yok; p95 CPU'dan düşük. Ölçüt sağlanmazsa `tidl_aktif` false kalır.
8. `tidl_aktif` ancak 7. adım kanıtıyla ve kullanıcı onayıyla true yapılır. Teslim paketi bu adımı beklemez.

## Raporlama

CPU ve TIDL sonuçları ayrı satırda yazılır. TIDL satırı ölçülmeden doldurulmaz. Zoo modeli sonucu takım modeli sonucu sayılmaz.
