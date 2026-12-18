# O1 TIDL test adımları

Bu liste TIDL işini CPU kaydından ayırır. TIDL bu makinede çalıştırılmadı.
`tidl_dogrulandi` false kalır. Sağlayıcı adı listede görünse de hızlandırma `NOT_TESTED` kalır.

1. CPU adımları bitmeden TIDL derlemesi başlatılmaz.
2. Kartta `python3 -c "import onnxruntime as ort; print(ort.get_available_providers())"` ile liste okunur. Bu satır hızlandırma ölçümü değildir.
3. `TIDLExecutionProvider` yoksa derleme başlatılmaz.
4. `TIDL_TOOLS_PATH` ve model dosyası yoksa derleme başlatılmaz.
5. Derleme `src/vision/runtime.py` içindeki `compile` kapısından geçer. Başarı yazılmaz.
6. TIDL çıkarımı ayrı oturumdur. CPU süresi TIDL süresi yerine yazılmaz.
7. Ağırlık AGPL-3.0 dağıtımı kapanmadan yayımlanmaz.
8. TIDL sonucu, kart ölçümü olmadan rapora yazılmaz.
