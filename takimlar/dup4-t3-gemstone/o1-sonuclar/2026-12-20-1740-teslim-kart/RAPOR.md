# 20 Aralık 2026, 17:45–17:53: teslim dalı O1 kartında (yalnız CPU)

Kart o1-05 (ort 1.15.0, cv2 4.5.4, numpy 1.26.4). TIDL, remoteproc, IPC veya reboot yapılmadı. Commit, push ve merge yapılmadı. Ürün modeli V19 (`a83b130f…`); teslim dalındaki kopya ile karttaki kopya aynı sha.

İki paket `teslim_paket_yap.py` ile üretildi. Ağırlıklar (`.onnx`, `.pt`, `.bin`, `.zip`) pakete girmedi. V19 kartta `~/o1-aktarim/model/` altından `model/v19_best.onnx` yoluna kopyalandı, koşu sonunda silindi.

| Paket | İçerik | sha256 (ilk 16) |
|---|---|---|
| `teslim_temiz.tar.gz` | `origin/teslim/final` 833ffa6, değişikliksiz (1085 dosya) | `6a6bfe74cc4d8029` |
| `teslim_agac.tar.gz` | 833ffa6 + commitlenmemiş E01 kanıt işareti (1087 dosya; 4 değişen, 2 yeni) | `8586ccded05e99b9` |

## Jüri girişi (`degerlendir.sh`, 301 görüntü, CPUExecutionProvider)

| Paket | F1 | Precision | Recall | Doğru / fazla / kaçan | Ort. gecikme | p95 | FPS | RAM |
|---|---|---|---|---|---|---|---|---|
| temiz | 0.99884 | 0.99846 | 0.99923 | 1296 / 2 / 1 | 442.8 ms | 763.4 ms | 2.26 | 203 MB |
| E01 işaretli | 0.99884 | 0.99846 | 0.99923 | 1296 / 2 / 1 | 440.1 ms | 759.4 ms | 2.27 | 203 MB |

Çıkış kodu iki pakette de 0; `sonuc.json` ve `tahminler.json` yazıldı. Süre ölçümü kartta CPU üzerindedir, TIDL hızlandırması değildir. Bu set kutu tespiti içindir; karar noktası Micro F1 değildir.

## Testler (`kart_testler.py`, pytest yok)

| Paket | Geçti | Kaldı | İçe aktarılamadı |
|---|---|---|---|
| temiz | 201 | 16 | 2 |
| E01 işaretli | 205 | 16 | 2 |

Fark yalnız yeni `test_e01_kanit.py` testleri (4 test, kartta geçti). Kalan ve içe aktarılamayan testler iki pakette aynı.

Kalan 18 sorunun dağılımı:

- PC'de de kalan (önceden var): `test_plan_sirasi::test_sentetik_oturum_planlari`, `test_v19::test_windows_etiket_yolu`, `test_vision_integration::test_test_egitim_kesisimi_yok`, `test_yeni_kare` (2), `test_yuva::test_gercek_goruntu_bos_yuva_yazmaz`, içe aktarma: `test_inceleme_kayit`, `test_yuva_otomatik`.
- Atlanan test (5): `test_segman_geometri` `SkipTest` yükseltir (v24 kareleri depoda yok). `kart_testler.py` bunu "kaldı" sayar; pytest "skipped" sayar.
- Kart ortamı: `test_edge::test_bu_makine_cikarim_yazmaz` ve `test_o1_probe::test_bu_makine_kart_degildir` makinenin O1 olmadığını varsayar. `test_vision_integration::test_senaryo_hata_yazmaz` TIDL sağlayıcısının listede olmadığını varsayar; kartta `SAGLAYICI_VAR` döner, ölçüm yazılmaz.
- Paket kapsamı: `test_v19::test_model_ozetleri` ve `test_segman_pilot::test_modul_v21_dosyasi_duruyor` V20/V21 ağırlıklarını arar; ağırlıklar pakete girmedi.

`kart_testler.py` yalnız modül düzeyindeki `test_` fonksiyonlarını koşar; `unittest.TestCase` sınıfları kartta koşulmadı. PC'deki pytest (aynı E01 ağacı): 241 geçti, 10 kaldı, 9 atlandı, 2 içe aktarma hatası; bunlar önceden var.

## Kart durumu

Koşudan önce ve sonra iki C7x çekirdeği `running`, D durumunda süreç yok, dmesg'de rproc/mbox/rpmsg hatası yok. Model kopyaları silindi.

## Dosyalar

- `kart-temiz/o1-teslim-temiz-2026-12-20-1745.sonuc.tar.gz` (`09114ac1…`)
- `kart-e01/o1-teslim-e01-2026-12-20-1745.sonuc.tar.gz` (`3bccdf3e…`)
- Kartta: `~/o1-teslim-temiz-2026-12-20-1745`, `~/o1-teslim-e01-2026-12-20-1745`
