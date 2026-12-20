"""Kart hash listesini Windows yedekleriyle karsilastirir."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1] / "o1-sonuclar"
KART = {
    "README.txt": KOK / "README.txt",
    "cpu/cpu.csv": KOK / "cpu" / "cpu.csv",
    "cpu/cpu.json": KOK / "cpu" / "cpu.json",
    "cpu/cpu_kareler.csv": KOK / "cpu" / "cpu_kareler.csv",
    "kart_kimlik.json": KOK / "kart_kimlik.json",
    "kart_kontrol.json": KOK / "kart_kontrol.json",
    "paket_dogrulama.json": KOK / "paket_dogrulama.json",
    "tidl_dogrulama.json": KOK / "tidl_dogrulama.json",
    "cpu_perf/opencv_t1.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "opencv_t1.csv",
    "cpu_perf/opencv_t1.json": KOK / "2026-12-18-1126" / "cpu_perf" / "opencv_t1.json",
    "cpu_perf/opencv_t1_kareler.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "opencv_t1_kareler.csv",
    "cpu_perf/opencv_t2.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "opencv_t2.csv",
    "cpu_perf/opencv_t2.json": KOK / "2026-12-18-1126" / "cpu_perf" / "opencv_t2.json",
    "cpu_perf/opencv_t2_kareler.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "opencv_t2_kareler.csv",
    "cpu_perf/opencv_t4.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "opencv_t4.csv",
    "cpu_perf/opencv_t4.json": KOK / "2026-12-18-1126" / "cpu_perf" / "opencv_t4.json",
    "cpu_perf/opencv_t4_kareler.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "opencv_t4_kareler.csv",
    "cpu_perf/ort_t1.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "ort_t1.csv",
    "cpu_perf/ort_t1.json": KOK / "2026-12-18-1126" / "cpu_perf" / "ort_t1.json",
    "cpu_perf/ort_t1_kareler.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "ort_t1_kareler.csv",
    "cpu_perf/ort_t2.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "ort_t2.csv",
    "cpu_perf/ort_t2.json": KOK / "2026-12-18-1126" / "cpu_perf" / "ort_t2.json",
    "cpu_perf/ort_t2_kareler.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "ort_t2_kareler.csv",
    "cpu_perf/ort_t4.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "ort_t4.csv",
    "cpu_perf/ort_t4.json": KOK / "2026-12-18-1126" / "cpu_perf" / "ort_t4.json",
    "cpu_perf/ort_t4_kareler.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "ort_t4_kareler.csv",
    "cpu_perf/ozet.csv": KOK / "2026-12-18-1126" / "cpu_perf" / "ozet.csv",
    "cpu_perf/ozet.json": KOK / "2026-12-18-1126" / "cpu_perf" / "ozet.json",
    "o1_dogrulama/kart_kimlik.json": KOK / "2026-12-18-1126" / "o1_dogrulama" / "kart_kimlik.json",
    "tam_301/kart_301.csv": KOK / "2026-12-18-1126" / "tam_301" / "kart_301.csv",
    "tam_301/kart_301.json": KOK / "2026-12-18-1126" / "tam_301" / "kart_301.json",
    "tam_301/kart_301_hatali.json": KOK / "2026-12-18-1126" / "tam_301" / "kart_301_hatali.json",
    "tam_301/kart_301_sinif.csv": KOK / "2026-12-18-1126" / "tam_301" / "kart_301_sinif.csv",
    "tam_301/kart_301_tahminler.json": KOK / "2026-12-18-1126" / "tam_301" / "kart_301_tahminler.json",
    "tidl_ortam/tidl_firmware.json": KOK / "2026-12-18-1126" / "tidl_ortam" / "tidl_firmware.json",
    "tidl_ortam/tidl_ortam.json": KOK / "2026-12-18-1126" / "tidl_ortam" / "tidl_ortam.json",
    "tidl_ortam/tidl_remoteproc.json": KOK / "2026-12-18-1126" / "tidl_ortam" / "tidl_remoteproc.json",
}

BEKLENEN = {
    "README.txt": "558661e3724730b91f72b094f13e8d038c5d52033a2baa47e606abf3d75535b4",
    "cpu/cpu.csv": "f61c9e64bac6c2e458561fef69d8bad817b8f8912ef4aed69ec0b9155f94c202",
    "cpu/cpu.json": "37988203bb0c81139c7d0e526ab1249c71d448d146b657c44d50e23b5c86af62",
    "cpu/cpu_kareler.csv": "95b2d9912ad6087abbf91f154185f74727532bf9998ce8bac399fb7874164afc",
    "cpu_perf/opencv_t1.csv": "c4a90144d76e0f38e684ef5832296cb41b9ab46b24a8cf7343831dddc94c7de5",
    "cpu_perf/opencv_t1.json": "cc217e91180ce598e6c7ae120ed75a9f18e1856f8f90af4ccf809350f05093d5",
    "cpu_perf/opencv_t1_kareler.csv": "0d0cd37b7465ec3aece15c6886effaf733cf4066b90541fda7c71bc311a7a843",
    "cpu_perf/opencv_t2.csv": "fe589d87bff6561001848a1c2c6e449dc4e9a5513fa05e2fa2c28af7eb490d31",
    "cpu_perf/opencv_t2.json": "63c3358b84b4639be02f55431fcc4c31a0973193ce3ad2a4416fcd78cc9b715d",
    "cpu_perf/opencv_t2_kareler.csv": "a59eb5c555a911713cfe8cbfc98bb99cf1bebaa6f2c8de33e07face720f207a1",
    "cpu_perf/opencv_t4.csv": "a5791b2e683376581cbdedd8ee87ae515d7c7d91771e33e5340f6aecdd35a9f4",
    "cpu_perf/opencv_t4.json": "d69875b7b289f33c41373cf5fc6abf09776fcbd000dff290f3cf0bc3669cb924",
    "cpu_perf/opencv_t4_kareler.csv": "4dcbefae21244b000a81cc27b55639e39d0451aa40950c31fbf943f8c3ee5d10",
    "cpu_perf/ort_t1.csv": "360038987d517872b8bea8eb394bec5055402cf128fcf3e1952fc7854760f859",
    "cpu_perf/ort_t1.json": "ea53ff02f1649a6d3a4a8cf3045658490b469c4b3cb0f2e442d680255c1ace83",
    "cpu_perf/ort_t1_kareler.csv": "97cea8cfe4c09c6144c1abe2b491e915dc905a9e9227e1900d1f39045c4e33cd",
    "cpu_perf/ort_t2.csv": "dcacbbc71b180b5c63032f3d595caf74792f9268336bf3d85800dd9b2e8a00cd",
    "cpu_perf/ort_t2.json": "e653e59a2145b17e890bcfd28f576ec1bce361563ff72fb13701ea038076727f",
    "cpu_perf/ort_t2_kareler.csv": "e50150a96f242270d59440fc6e1b79f1a24a3a9d90f84cba7c3a7fc3ce565fb0",
    "cpu_perf/ort_t4.csv": "7c3d93a228bc66ebfe6bd7ec37058ada98b1a45ce94e2c7ce9f60f3aeaaf076f",
    "cpu_perf/ort_t4.json": "d1792769f5e9394b1f922737f9ed241d4550201fa52df893c5f7f82645ed02dc",
    "cpu_perf/ort_t4_kareler.csv": "8855e6cbc08a6858192c8f5dae5b12d3e3167eb5f583ae5d7fc870a7f54629c6",
    "cpu_perf/ozet.csv": "ba0a1f6ad67c404df50d3175eb270321f8fd8c6f2f4f92c39485198ea4901691",
    "cpu_perf/ozet.json": "f5a82136eb5ac01740b105b39ea577e3098f1a0a1a3dbba3f5e619f219497ddb",
    "kart_kimlik.json": "17bcce198b648bc13974809399375d6e884919bc9b203cbd4cc33e8cf63ac544",
    "kart_kontrol.json": "9f7ed82398eb42ea4140a2d377a13b150d48154fdc6a779908a231a4675a5586",
    "o1_dogrulama/kart_kimlik.json": "0bba0a6446943f99198a025bdee5b265bd9b605d004b2567e0f21804349ac384",
    "paket_dogrulama.json": "4c0082387f0e7d03ba2ee680182516ad72ce4535db15d1eb1fb7cf050d51f29b",
    "tam_301/kart_301.csv": "9db06546da89639313e55469c50198e7a94a68950b23d9cf4ef8acc39dcfb285",
    "tam_301/kart_301.json": "a9762534a9e95de8b91143f23cc896a1597b3991050d3e2c2206c4ce68905dec",
    "tam_301/kart_301_hatali.json": "09f47718634c3389508c0fc10eadb75d16eb50973183b3929af32c1122de9a92",
    "tam_301/kart_301_sinif.csv": "741c6d2c3d7ae475104bd96a7399169c75766c1b98b8e6711885f25894f756c4",
    "tam_301/kart_301_tahminler.json": "a1d677b04f105ea69777c9d33ce1684db12b3d9e3ebf912b24a80d79b735c0cb",
    "tidl_dogrulama.json": "f54aa8ca471b246080cca8d9001baefb5c997fbaa8f40e1d31a20882adbec5a8",
    "tidl_ortam/tidl_firmware.json": "e5046f819c214168d4b8774036a3305001d0438465b85bfc185b50a989520484",
    "tidl_ortam/tidl_ortam.json": "037978bc935a13730d26dd14abaf6eda647adf34512efaa10ef1e75cc37e15d6",
    "tidl_ortam/tidl_remoteproc.json": "296ab5254eb0b31213a5459fe7d32f006b36a6a22377db2b555c2fd807993ecf",
}

eksik = []
uyusmaz = []
for ad, yol in KART.items():
    if not yol.is_file():
        eksik.append(ad)
        continue
    ozet = hashlib.sha256(yol.read_bytes()).hexdigest()
    if ozet != BEKLENEN[ad]:
        uyusmaz.append({"dosya": ad, "windows": ozet, "kart": BEKLENEN[ad]})

print(json.dumps({
    "kart_dosya": len(BEKLENEN),
    "eksik": eksik,
    "uyusmaz": uyusmaz,
    "eslesen": len(BEKLENEN) - len(eksik) - len(uyusmaz),
}, ensure_ascii=False, indent=2))
