"""YOLOv8 kod cozme dugumlerini TIDL disinda birakan secenekleri yazar.

Bas konvolusyonlari (cv2.x.2, cv3.x.2) C7x'te kalir. Seviye birlestirmeden
sonraki her dugum (Concat, DFL, Sigmoid, kutu cozme) ARM'da float calisir.
"""

import json
import sys

import onnx

model = onnx.load(sys.argv[1])
baslangic = {"/model.23/Concat", "/model.23/Concat_1", "/model.23/Concat_2"}
uretici = {}
for n in model.graph.node:
    for o in n.output:
        uretici[o] = n.name
kirli = set()
ret = []
for n in model.graph.node:
    if n.name in baslangic or any(uretici.get(i) in kirli for i in n.input):
        kirli.add(n.name)
        if n.op_type != "Constant":
            ret.append(n.name)
eksik = baslangic - kirli
if eksik:
    raise SystemExit("baslangic dugumu yok: {0}".format(sorted(eksik)))
bas_cikislari = []
for n in model.graph.node:
    if n.op_type == "Conv" and (n.name.endswith("cv2.0.2/Conv") or n.name.endswith("cv2.1.2/Conv")
                                or n.name.endswith("cv2.2.2/Conv") or n.name.endswith("cv3.0.2/Conv")
                                or n.name.endswith("cv3.1.2/Conv") or n.name.endswith("cv3.2.2/Conv")):
        bas_cikislari.append(n.output[0])
if len(bas_cikislari) != 6:
    raise SystemExit("bas konvolusyonu sayisi 6 degil: {0}".format(bas_cikislari))
ek = {"deny_list:layer_name": ",".join(ret)}
if len(sys.argv) > 2 and sys.argv[2] == "16bit_cikis":
    ek["advanced_options:output_feature_16bit_names_list"] = ",".join(bas_cikislari)
sys.stderr.write("ret={0} dugum, bas_cikislari={1}\n".format(len(ret), bas_cikislari))
print(json.dumps(ek))
