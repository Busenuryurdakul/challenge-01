"""Yerel operatör kaydı. Yalnız 127.0.0.1 ve izinli yollar.

    py -3 src/ui_server.py --kayit kayitlar
"""

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import unquote, urlparse
from urllib.request import urlopen

KOK = Path(__file__).resolve().parents[1]
GORSEL_UZANTI = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}
if str(KOK / "src") not in sys.path:
    sys.path.insert(0, str(KOK / "src"))

from ui_feed import anlik
from ui_kare import coz as kare_coz


IZINLI = {
    "/ui/index.html": (KOK / "ui" / "index.html", "text/html; charset=utf-8"),
    "/ui/app.js": (KOK / "ui" / "app.js", "text/javascript; charset=utf-8"),
    "/ui/style.css": (KOK / "ui" / "style.css", "text/css; charset=utf-8"),
    "/examples/observation.json": (KOK / "examples" / "observation.json", "application/json; charset=utf-8"),
    "/examples/decision.json": (KOK / "examples" / "decision.json", "application/json; charset=utf-8"),
    "/examples/recovery.json": (KOK / "examples" / "recovery.json", "application/json; charset=utf-8"),
    "/examples/verification.json": (KOK / "examples" / "verification.json", "application/json; charset=utf-8"),
    "/configs/assembly_recipe.json": (KOK / "configs" / "assembly_recipe.json", "application/json; charset=utf-8"),
}


class YerelArayuz(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.client_address[0] not in ("127.0.0.1", "::1"):
            self.send_error(403)
            return
        yol = unquote(urlparse(self.path).path)
        if ".." in yol or "\\" in yol or "expected.json" in yol:
            self.send_error(404)
            return
        if yol in ("/", "/ui", "/ui/"):
            self.send_response(302)
            self.send_header("Location", "/ui/index.html")
            self.end_headers()
            return
        if yol == "/api/durum":
            govde = json.dumps(
                anlik(self.server.kayit_koku),
                ensure_ascii=False,
            ).encode("utf-8")
            self._govde(200, "application/json; charset=utf-8", govde)
            return
        izin = IZINLI.get(yol)
        if izin is None:
            izin = self._gorsel(yol)
        if izin is None or not izin[0].is_file():
            self.send_error(404)
            return
        self._govde(200, izin[1], izin[0].read_bytes())

    def do_POST(self):
        if self.client_address[0] not in ("127.0.0.1", "::1"):
            self.send_error(403)
            return
        yol = unquote(urlparse(self.path).path)
        if yol != "/api/kare":
            self.send_error(404)
            return
        try:
            uzun = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            uzun = 0
        if uzun < 1 or uzun > 8000000:
            self._json(400, {"hata": "boyut"})
            return
        try:
            sonuc = kare_coz(self.rfile.read(uzun))
        except Exception:
            self._json(500, {"hata": "cikarim_yok"})
            return
        self._json(200 if "hata" not in sonuc else 400, sonuc)

    def _json(self, kod, veri):
        self._govde(kod, "application/json; charset=utf-8", json.dumps(veri, ensure_ascii=False).encode("utf-8"))

    def _gorsel(self, yol):
        if yol.startswith("/ui/gorsel/"):
            ad = yol[len("/ui/gorsel/"):]
            if not ad or "/" in ad or ad in (".", ".."):
                return None
            hedef = (KOK / "ui" / "gorsel" / ad).resolve()
            beklenen = (KOK / "ui" / "gorsel").resolve()
            if hedef.parent != beklenen:
                return None
            tur = GORSEL_UZANTI.get(hedef.suffix.lower())
            return (hedef, tur) if tur else None
        if not yol.startswith("/goruntu/"):
            return None
        parcalar = [parca for parca in yol[len("/goruntu/"):].split("/") if parca]
        if not parcalar or any(parca in (".", "..") for parca in parcalar):
            return None
        hedef = (KOK.joinpath(*parcalar)).resolve()
        kok = KOK.resolve()
        if hedef != kok and kok not in hedef.parents:
            return None
        tur = GORSEL_UZANTI.get(hedef.suffix.lower())
        if tur is None or hedef.name == "expected.json":
            return None
        return (hedef, tur)

    def log_message(self, bicim, *args):
        return

    def _govde(self, kod, tur, govde):
        self.send_response(kod)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(govde)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(govde)


def ac_sunucu(kayit_koku, port=8765):
    sunucu = ThreadingHTTPServer(("127.0.0.1", port), YerelArayuz)
    sunucu.kayit_koku = Path(kayit_koku)
    return sunucu


def cek(port):
    try:
        with urlopen("http://127.0.0.1:{0}/api/durum".format(port), timeout=2) as yanit:
            return json.loads(yanit.read().decode("utf-8"))
    except (URLError, TimeoutError, OSError, json.JSONDecodeError):
        return {"bagli": False, "uyari": "baglanti_kesildi", "cikarim_yapildi": False}


def main(argv=None):
    ayristirici = argparse.ArgumentParser(description="Yerel operatör ekranı. Yalnız 127.0.0.1 dinler.")
    ayristirici.add_argument("--kayit", type=Path, default=KOK / "kayitlar")
    ayristirici.add_argument("--port", type=int, default=8765)
    argumanlar = ayristirici.parse_args(argv)
    sunucu = ac_sunucu(argumanlar.kayit, argumanlar.port)
    print("http://127.0.0.1:{0}/ui/".format(sunucu.server_address[1]))
    sunucu.serve_forever()


if __name__ == "__main__":
    main()
