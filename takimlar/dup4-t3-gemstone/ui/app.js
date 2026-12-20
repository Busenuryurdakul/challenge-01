/* Yüklenen kayıtları gösterir. Karar, plan veya doğrulama üretmez. */

var durum = {
  gozlem: null,
  karar: null,
  recovery: null,
  dogrulama: null,
  recete: null,
  dama: null,
  adg: null,
  kurtarmaNeden: null,
  dogrulamaNeden: null,
  canliKaynak: false,
  temsil: false,
  uretim: false,
  cikarim: false,
  eski: false,
  baglanti: null
};

var canli = { acik: false, zamanlayici: null };
var butunlesik = { acik: false, yeniOturum: true };

var PARCA_ADLARI = {
  shaft: "Mil",
  bearing: "Rulman",
  washer: "Pul",
  circlip: "Segman",
  cover: "Kapak"
};

var PARCA_ALT = {
  shaft: "Ana mil",
  bearing: "Bilyalı rulman",
  washer: "Düz pul",
  circlip: "Kilitleme halkası",
  cover: "Gövde kapağı"
};

var PARCA_GORSEL = {
  shaft: "gorsel/kart-mil.png",
  bearing: "gorsel/kart-rulman.png",
  washer: "gorsel/kart-pul.png",
  circlip: "gorsel/kart-segman.png",
  cover: "gorsel/kart-kapak.png"
};

var MONTAJ = {
  FULL: "tam",
  PARTIAL: "kısmi",
  MISSING: "yok",
  UNKNOWN: "belirsiz"
};

var RISK = {
  VALID: "geçerli",
  FAULTY: "hatalı",
  RISKY: "riskli",
  UNVERIFIED: "doğrulanamadı"
};

var EYLEM = {
  REMOVE: "sök",
  ACCESS: "eriş",
  ADJUST: "düzelt",
  INSTALL: "tak",
  CLOSE: "kapat",
  INSPECT: "incele"
};

var ORNEKLER = {
  gozlem: "../examples/observation.json",
  karar: "../examples/decision.json",
  recovery: "../examples/recovery.json",
  dogrulama: "../examples/verification.json",
  recete: "../configs/assembly_recipe.json"
};

document.getElementById("ornek-yukle").addEventListener("click", ornekleriYukle);
document.getElementById("canli-izle").addEventListener("click", function () {
  canliDegistir();
  if (canli.acik) {
    ekranAc("denetim");
  }
});
document.getElementById("hata-ozet").addEventListener("click", function (olay) {
  var dugme = olay.target.closest("[data-kod]");
  if (!dugme) {
    return;
  }
  var kod = dugme.getAttribute("data-kod");
  seciliKod = seciliKod === kod ? "" : kod;
  hataOzetCiz();
  durumlarCiz();
  sahneCiz();
  kameraCiz();
});
document.getElementById("deneme-ac").addEventListener("click", denemeAc);
document.getElementById("deneme-cek").addEventListener("click", denemeCek);
document.getElementById("deneme-analiz").addEventListener("click", denemeCoz);
(function () {
  var yeni = document.getElementById("butunlesik-yeni");
  if (yeni) {
    yeni.addEventListener("click", function () {
      butunlesik.yeniOturum = true;
      denemeYaz("Yeni oturum hazır. Sonraki kare ilk karar noktası olur.");
    });
  }
  fetch("/api/uygulama", { cache: "no-store" })
    .then(function (yanit) { return yanit.ok ? yanit.json() : null; })
    .then(function (kayit) {
      if (!kayit || kayit.butunlesik !== true) {
        return;
      }
      butunlesik.acik = true;
      var panel = document.getElementById("butunlesik-ayar");
      if (panel) {
        panel.hidden = false;
      }
      var aciklama = document.getElementById("analiz-aciklama");
      if (aciklama) {
        aciklama.textContent = "Kare, V20 aday modeli ve ayrı yapılandırmayla gerçek zincirden geçer. Ürün modeli V19 durur. Üretim kapısı kapalıdır.";
      }
      dolulukCiz();
      var mod = document.getElementById("mod");
      if (mod) {
        mod.textContent = "Aday bütünleşik · temsilî";
      }
    })
    .catch(function () {});
})();
document.getElementById("deneme-kapat").addEventListener("click", function () {
  denemeKapat();
  denemeYaz("Kamera kapandı. Kayıt değişmedi.");
});
document.getElementById("deneme-dosya-ac").addEventListener("click", function () {
  document.getElementById("deneme-dosya-sec").click();
});
document.getElementById("deneme-dosya-sec").addEventListener("change", denemeDosya);
(function () {
  var alan = document.getElementById("gorsel-birak");
  if (!alan) {
    return;
  }
  alan.addEventListener("dragover", function (olay) {
    olay.preventDefault();
    alan.classList.add("uzerinde");
  });
  alan.addEventListener("dragleave", function () {
    alan.classList.remove("uzerinde");
  });
  alan.addEventListener("drop", function (olay) {
    olay.preventDefault();
    alan.classList.remove("uzerinde");
    var secim = olay.dataTransfer && olay.dataTransfer.files && olay.dataTransfer.files[0];
    denemeDosyaAl(secim);
  });
})();
document.getElementById("kayitlari-temizle").addEventListener("click", function () {
  canliDurdur();
  durum = {
    gozlem: null,
    karar: null,
    recovery: null,
    dogrulama: null,
    recete: null,
    dama: null,
    adg: null,
    kurtarmaNeden: null,
    dogrulamaNeden: null,
    canliKaynak: false,
    temsil: false,
    uretim: false,
    cikarim: false,
    eski: false,
    baglanti: null
  };
  notYaz("Kayıtlar ekrandan kaldırıldı.");
  ciz();
});

Array.prototype.forEach.call(document.querySelectorAll("[data-kaldir]"), function (dugme) {
  dugme.addEventListener("click", function () {
    var alanAdi = dugme.getAttribute("data-kaldir");
    durum[alanAdi] = null;
    if (alanAdi === "recovery") {
      durum.kurtarmaNeden = null;
    }
    if (alanAdi === "dogrulama") {
      durum.dogrulamaNeden = null;
    }
    notYaz("Seçilen kayıt ekrandan kaldırıldı. Yeni sonuç üretilmedi.");
    ciz();
  });
});

baglaDosya("dosya-gozlem", "gozlem");
baglaDosya("dosya-karar", "karar");
baglaDosya("dosya-recovery", "recovery");
baglaDosya("dosya-dogrulama", "dogrulama");
baglaDosya("dosya-recete", "recete");

Array.prototype.forEach.call(document.querySelectorAll("[data-ekran]"), function (dugme) {
  dugme.addEventListener("click", function () {
    ekranAc(dugme.getAttribute("data-ekran"));
  });
});

function baglaDosya(kimlik, alan) {
  document.getElementById(kimlik).addEventListener("change", function (olay) {
    var dosya = olay.target.files && olay.target.files[0];
    var ad = olay.target.parentNode.querySelector("span");
    if (!dosya) {
      if (ad) {
        ad.textContent = "Dosya seçilmedi";
      }
      return;
    }
    if (ad) {
      ad.textContent = dosya.name;
    }
    var okuyucu = new FileReader();
    okuyucu.onload = function () {
      elleMod();
      try {
        durum[alan] = JSON.parse(okuyucu.result);
        notYaz(dosya.name + " yüklendi.");
      } catch (hata) {
        durum[alan] = null;
        notYaz(dosya.name + " okunamadı. Kayıt gösterilmedi.");
      }
      ciz();
    };
    okuyucu.readAsText(dosya);
  });
}

function ornekleriYukle() {
  elleMod();
  var anahtarlar = Object.keys(ORNEKLER);
  var kalan = anahtarlar.length;
  var hataVar = false;
  anahtarlar.forEach(function (anahtar) {
    fetch(ORNEKLER[anahtar])
      .then(function (yanit) {
        if (!yanit.ok) {
          throw new Error("yok");
        }
        return yanit.json();
      })
      .then(function (kayit) {
        durum[anahtar] = kayit;
      })
      .catch(function () {
        hataVar = true;
        durum[anahtar] = null;
      })
      .then(function () {
        kalan -= 1;
        if (kalan === 0) {
          notYaz(hataVar
            ? "Örnekler okunamadı. Sayfayı takım klasöründen yerel sunucu ile açın veya dosya seçin."
            : "Temsilî örnekler yüklendi. Bu kayıtlar ölçülmüş montaj değildir.");
          ciz();
        }
      });
  });
}

function ciz() {
  modCiz();
  kameraCiz();
  parcalarCiz();
  durumlarCiz();
  hataOzetCiz();
  sahneCiz();
  damaCiz();
  adgCiz();
  baglantiCiz();
  ozetCiz();
  adaylarCiz();
  kayitlarCiz();
  jsonCiz();
}

var SAYFA = {
  genel: "Genel bakış",
  denetim: "Canlı denetim",
  sss: "Sıkça sorulan sorular"
};

function ekranAc(ad) {
  if (!SAYFA[ad]) {
    ad = "genel";
  }
  Array.prototype.forEach.call(document.querySelectorAll("[data-gorunum]"), function (bolum) {
    bolum.hidden = bolum.getAttribute("data-gorunum") !== ad;
  });
  Array.prototype.forEach.call(document.querySelectorAll(".menu-oge[data-ekran]"), function (dugme) {
    dugme.classList.toggle("aktif", dugme.getAttribute("data-ekran") === ad);
  });
  var baslik = document.getElementById("sayfa-baslik");
  if (baslik) {
    baslik.textContent = SAYFA[ad];
  }
  var ust = document.getElementById("sayfa-ust");
  if (ust) {
    ust.textContent = "ASSEMBLYVISION / " + SAYFA[ad].toLocaleUpperCase("tr-TR");
  }
  document.body.setAttribute("data-sayfa", ad);
  document.body.classList.toggle("denetimde", ad === "denetim" && canli.acik);
  window.scrollTo(0, 0);
}

function adimAc(ad) {
  Array.prototype.forEach.call(document.querySelectorAll("[data-adim]"), function (sekme) {
    var acik = sekme.getAttribute("data-adim") === ad;
    sekme.classList.toggle("aktif", acik);
    sekme.setAttribute("aria-selected", acik ? "true" : "false");
  });
  Array.prototype.forEach.call(document.querySelectorAll("[data-adim-icerik]"), function (bolum) {
    bolum.hidden = bolum.getAttribute("data-adim-icerik") !== ad;
  });
}

function temaAyarla(tema) {
  var koyu = tema === "dark";
  document.documentElement.setAttribute("data-theme", koyu ? "dark" : "light");
  try {
    localStorage.setItem("av-tema", koyu ? "dark" : "light");
  } catch (hata) {}
  Array.prototype.forEach.call(document.querySelectorAll("[data-tema]"), function (dugme) {
    var secili = dugme.getAttribute("data-tema") === (koyu ? "dark" : "light");
    dugme.classList.toggle("aktif", secili);
    dugme.setAttribute("aria-pressed", secili ? "true" : "false");
  });
}

function kaydir(kimlik) {
  var hedef = document.getElementById(kimlik);
  if (hedef) {
    hedef.scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

var ISTASYONLAR = [
  { x: 30, y: 52, kisa: "Görüntü girişi", ad: "Görüntü giriş ve kamera istasyonu", metin: "İncelenecek montaj görüntüsü buradan girer. Cihazdaki PNG, JPG veya WEBP görseli seçilir ya da kameradan Çek ile kare alınır. Kare yalnız bu bilgisayardaki yerel sunucuya gider.", eylem: "Canlı denetime git", ekran: "denetim", adim: "tespit" },
  { x: 37, y: 38, kisa: "Parça besleme", ad: "Parça besleme ve depolama alanı", metin: "Mil, rulman, pul, segman ve kapak burada gruplanır. Her parçanın montajdaki görevi aşağıdaki kartlarda anlatılır.", eylem: "Parçaları incele", kaydir: "parca-tanitim" },
  { x: 44, y: 52, kisa: "Montaj", ad: "Mekanik montaj istasyonu", metin: "Redüktör grubunun eksenel montaj sırası burada izlenir. Kayıt yoksa temsilî patlatılmış görünüm gösterilir. Karar kaydı gelince parça durumları yazılır.", eylem: "Montaj görünümüne in", kaydir: "montaj" },
  { x: 56, y: 43, kisa: "Optik inceleme", ad: "Optik inceleme kabini", metin: "Kare, bu bilgisayarda çalışan ONNX modeline gider. Model beş sınıfta aday kutu ve güven puanı döndürür. Kare analizi montaj kararı değildir.", eylem: "Görüntü incelemesine geç", ekran: "denetim", adim: "tespit" },
  { x: 66, y: 32, kisa: "Karar ve kalite", ad: "Karar ve kalite kontrol merkezi", metin: "Ana uygulamanın yazdığı gözlem, karar, Recovery ve doğrulama kayıtları burada okunur. ADG, DAMA ve MCRA çıktıları kayıtta varsa gösterilir. Bu ekran karar üretmez.", eylem: "Analiz adımına git", ekran: "denetim", adim: "analiz" },
  { x: 76, y: 49, kisa: "O1 uç donanım", ad: "T3 Gemstone O1 uç donanım merkezi", metin: "Hedef çalışma kartıdır. Bu ekran karta bağlanmaz. FPS, gecikme ve kart durumu kayıtta yoksa kayıt yok yazılır.", eylem: "Kayıtlar adımına git", ekran: "denetim", adim: "kayitlar" }
];
var seciliIstasyon = 0;

function istasyonCiz() {
  var harita = document.getElementById("harita");
  var kutu = document.getElementById("istasyon");
  if (!harita || !kutu) {
    return;
  }
  if (!harita.querySelector(".pin")) {
    ISTASYONLAR.forEach(function (istasyon, sira) {
      var pin = document.createElement("button");
      pin.type = "button";
      pin.className = "pin";
      pin.style.left = istasyon.x + "%";
      pin.style.top = istasyon.y + "%";
      pin.setAttribute("aria-label", "İstasyon " + (sira + 1) + ": " + istasyon.ad);
      pin.innerHTML = (sira + 1) + "<span>" + kacis(istasyon.kisa) + "</span>";
      pin.addEventListener("click", function () {
        seciliIstasyon = sira;
        istasyonCiz();
      });
      harita.appendChild(pin);
    });
  }
  Array.prototype.forEach.call(harita.querySelectorAll(".pin"), function (pin, sira) {
    pin.classList.toggle("aktif", sira === seciliIstasyon);
    pin.setAttribute("aria-pressed", sira === seciliIstasyon ? "true" : "false");
  });
  var s = ISTASYONLAR[seciliIstasyon];
  var adet = ISTASYONLAR.length;
  var onceki = (seciliIstasyon + adet - 1) % adet;
  var sonraki = (seciliIstasyon + 1) % adet;
  kutu.innerHTML = "<div class=\"istasyon-ust\"><span>Fabrika istasyonu</span><b>0" + (seciliIstasyon + 1) + " / 0" + adet + "</b></div>"
    + "<div class=\"istasyon-kesit\" role=\"img\" aria-label=\"" + kacis(s.kisa) + "\" style=\"background-position:" + ((s.x - 12.5) / 0.75) + "% " + ((s.y - 14) / 0.72) + "%\"></div>"
    + "<h3>" + kacis(s.ad) + "</h3><p>" + kacis(s.metin) + "</p>"
    + "<div class=\"istasyon-eylem\"><button type=\"button\" class=\"primary\" data-istasyon-git>" + kacis(s.eylem) + " →</button>"
    + "<div class=\"istasyon-sayfa\"><button type=\"button\" class=\"outline\" data-istasyon=\"" + onceki + "\">← İstasyon 0" + (onceki + 1) + "</button><button type=\"button\" class=\"outline\" data-istasyon=\"" + sonraki + "\">İstasyon 0" + (sonraki + 1) + " →</button></div></div>";
}

function adaylarCiz() {
  var kok = document.getElementById("adaylar");
  if (!kok) {
    return;
  }
  var gorulen = {};
  ((sonDeneme && sonDeneme.parcalar) || []).forEach(function (parca) {
    if (!gorulen[parca.name] || gorulen[parca.name].confidence < parca.confidence) {
      gorulen[parca.name] = parca;
    }
  });
  kok.innerHTML = ["shaft", "bearing", "washer", "circlip", "cover"].map(function (ad) {
    var parca = gorulen[ad];
    var oran = parca && sayi(parca.confidence) ? Math.round(parca.confidence * 100) : null;
    var sinif = oran === null ? "notr" : parca.confidence < 0.25 ? "uyari" : "olumlu";
    var yazi = oran === null ? "—" : "%" + oran;
    return "<li class=\"" + sinif + "\"><span>" + DENEME_AD[ad] + "</span><i><b style=\"width:" + (oran || 0) + "%\"></b></i><strong>" + yazi + "</strong></li>";
  }).join("");
  var indir = document.getElementById("kare-json");
  if (indir) {
    indir.disabled = !sonDeneme;
  }
}

var KAYIT_TURLERI = [
  ["gozlem", "Gözlem"],
  ["karar", "Karar"],
  ["recovery", "Recovery"],
  ["dogrulama", "Doğrulama"],
  ["recete", "Reçete"]
];

function kayitlarCiz() {
  var kok = document.getElementById("kayit-listesi");
  if (!kok) {
    return;
  }
  var satirlar = KAYIT_TURLERI.map(function (tur) {
    var kayit = durum[tur[0]];
    if (!kayit) {
      var neden = tur[0] === "recovery" && durum.kurtarmaNeden ? nedenYaz(durum.kurtarmaNeden)
        : tur[0] === "dogrulama" && durum.dogrulamaNeden ? nedenYaz(durum.dogrulamaNeden) : "";
      return "<tr><td>" + tur[1] + "</td><td>" + cip("kayıt yok", "notr") + "</td><td colspan=\"4\">" + kacis(neden || "—") + "</td></tr>";
    }
    if (tur[0] === "recete") {
      return "<tr><td>" + tur[1] + "</td><td>" + cip("yüklü", "notr") + "</td><td colspan=\"4\">" + kacis(degerYaz(kayit.recipe_id)) + " · " + kacis(degerYaz(kayit.role)) + " · " + kacis(degerYaz(alan(kayit.verification, "status"))) + "</td></tr>";
    }
    return "<tr><td>" + tur[1] + "</td><td>" + cip("yüklü", "notr") + "</td><td>" + kacis(degerYaz(kayit.session_id)) + "</td><td>" + kacis(degerYaz(kayit.decision_point_id)) + "</td><td>" + kacis(degerYaz(kayit.frame_id)) + "</td><td>" + kacis(zamanYaz(kayit.timestamp_ms)) + "</td></tr>";
  }).join("");
  kok.innerHTML = "<div class=\"tablo-kap\"><table class=\"tablo\"><thead><tr><th>Mesaj</th><th>Durum</th><th>Oturum</th><th>Karar noktası</th><th>Kare</th><th>Zaman</th></tr></thead><tbody>" + satirlar + "</tbody></table></div>";
}

function jsonKaydi() {
  var sec = document.getElementById("json-sec");
  var ad = sec ? sec.value : "kare";
  return ad === "kare" ? sonDeneme : durum[ad];
}

function jsonCiz() {
  var kok = document.getElementById("json-ham");
  if (!kok) {
    return;
  }
  var kayit = jsonKaydi();
  kok.textContent = kayit ? JSON.stringify(kayit, null, 2) : "Kayıt yok.";
}

function modCiz() {
  var mod = calismaModu();
  var oge = document.getElementById("mod");
  oge.textContent = mod.yazi;
  oge.className = "rozet " + mod.sinif;
}

function calismaModu() {
  if (durum.temsil) {
    if (butunlesik.acik && durum.cikarim) {
      return { yazi: "Aday bütünleşik · temsilî", sinif: "temsil" };
    }
    return { yazi: "Temsilî çalışma", sinif: "temsil" };
  }
  if (durum.uretim) {
    return { yazi: "Aday bütünleşik · üretim kapısı", sinif: "uyari" };
  }
  var kaynak = alan(durum.gozlem, "source");
  var receteRolu = alan(durum.recete, "role");
  var receteDurumu = alan(alan(durum.recete, "verification"), "status");
  if (durum.canliKaynak) {
    if (!durum.gozlem && !durum.karar && !durum.recovery && !durum.dogrulama) {
      return { yazi: "Canlı kayıt yok", sinif: "notr" };
    }
    if (kaynak === "camera") {
      return { yazi: "Kamera kaydı, çıkarım yapılmadı", sinif: "uyari" };
    }
    return { yazi: "Temsilî çalışma", sinif: "temsil" };
  }
  if (!durum.gozlem && !durum.karar && !durum.recovery && !durum.dogrulama) {
    return { yazi: "Kayıt yok", sinif: "notr" };
  }
  if (kaynak === "camera" && receteRolu === "production" && receteDurumu === "VERIFIED") {
    return { yazi: "Gerçek çalışma", sinif: "olumlu" };
  }
  if (kaynak === "camera") {
    return { yazi: "Kamera kaydı, reçete doğrulanmadı", sinif: "uyari" };
  }
  return { yazi: "Temsilî çalışma", sinif: "temsil" };
}

var denemeAkis = null;
var denemeHam = null;
var denemeSayac = null;
var denemeNet = { onceki: 0, ustuste: 0, sonCekim: 0, tuval: null };
var denemeSuruyor = false;
var sonDeneme = null;
var DENEME_AD = { shaft: "Mil", bearing: "Rulman", washer: "Pul", circlip: "Segman", cover: "Kapak" };

function denemeYaz(metin) {
  var oge = document.getElementById("deneme-durum");
  if (oge) {
    oge.textContent = metin;
  }
}

function denemeCekDugme(acik) {
  var cek = document.getElementById("deneme-cek");
  var analiz = document.getElementById("deneme-analiz");
  if (cek) {
    cek.disabled = !acik;
  }
  if (analiz && !acik && !denemeHam) {
    analiz.disabled = true;
  }
}

function denemeKapat() {
  if (denemeSayac) {
    clearInterval(denemeSayac);
    denemeSayac = null;
  }
  denemeHam = null;
  denemeCekDugme(false);
  if (denemeAkis) {
    denemeAkis.getTracks().forEach(function (iz) {
      iz.stop();
    });
    denemeAkis = null;
  }
  var tuval = document.getElementById("deneme-tuval");
  if (tuval) {
    tuval.hidden = true;
  }
  var video = document.getElementById("deneme-video");
  var dosya = document.getElementById("deneme-dosya");
  if (video) {
    video.pause();
    video.srcObject = null;
    if (video.src && video.src.indexOf("blob:") === 0) {
      URL.revokeObjectURL(video.src);
    }
    video.removeAttribute("src");
    video.hidden = true;
  }
  if (dosya) {
    if (dosya.src && dosya.src.indexOf("blob:") === 0) {
      URL.revokeObjectURL(dosya.src);
    }
    dosya.removeAttribute("src");
    dosya.hidden = true;
  }
  var bos = document.getElementById("deneme-bos");
  if (bos) {
    bos.hidden = false;
  }
}

function bagimsizKare() {
  var olayAlan = document.getElementById("butunlesik-olay");
  if (!olayAlan || olayAlan.value === "OBSERVE") {
    butunlesik.yeniOturum = true;
  }
}

function denemeAc() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    denemeYaz("Bu tarayıcı kamerayı açmadı.");
    return;
  }
  denemeKapat();
  butunlesik.yeniOturum = true;
  navigator.mediaDevices.getUserMedia({ video: true, audio: false }).then(function (akis) {
    denemeAkis = akis;
    var video = document.getElementById("deneme-video");
    video.srcObject = akis;
    video.hidden = false;
    document.getElementById("deneme-bos").hidden = true;
    video.play();
    denemeCekDugme(true);
    denemeYaz("Kamera açık. Çek ile kareyi al, sonra sonuç gelir.");
  }).catch(function () {
    denemeYaz("Kamera izni verilmedi veya kamera bulunamadı.");
  });
}

function denemeDosya(olay) {
  var secim = olay.target.files && olay.target.files[0];
  olay.target.value = "";
  denemeDosyaAl(secim);
}

function denemeDosyaAl(secim) {
  if (!secim) {
    return;
  }
  if (secim.type && secim.type.indexOf("image/") !== 0 && secim.type.indexOf("video/") !== 0) {
    denemeYaz("Bu dosya görsel değil. PNG, JPG veya WEBP seç.");
    return;
  }
  var ad = document.getElementById("gorsel-ad");
  if (ad) {
    ad.textContent = secim.name || "Görsel seçildi";
  }
  denemeKapat();
  bagimsizKare();
  var adres = URL.createObjectURL(secim);
  var videoMu = secim.type.indexOf("video/") === 0;
  if (videoMu) {
    var video = document.getElementById("deneme-video");
    video.src = adres;
    video.hidden = false;
    video.play();
  } else {
    var dosya = document.getElementById("deneme-dosya");
    dosya.src = adres;
    dosya.hidden = false;
  }
  document.getElementById("deneme-bos").hidden = true;
  denemeYaz(videoMu ? "Video seçildi. Çek ile kareyi al." : "Görsel eklendi. Analiz ediliyor.");
  var hazir = function () {
    denemeHamYaz(videoMu ? video : dosya);
    if (!videoMu) {
      denemeCoz();
    } else {
      denemeCekDugme(true);
    }
  };
  if (videoMu) {
    video.onloadeddata = hazir;
  } else {
    dosya.onload = hazir;
    if (dosya.complete) {
      hazir();
    }
  }
}

function denemeHamYaz(kaynak) {
  var tuval = document.getElementById("deneme-tuval");
  var genislik = kaynak.videoWidth || kaynak.naturalWidth;
  var yukseklik = kaynak.videoHeight || kaynak.naturalHeight;
  if (!genislik || !yukseklik || !tuval) {
    denemeYaz("Kare henüz hazır değil. Bir saniye bekleyip Çek'e bas.");
    return false;
  }
  if (!denemeHam) {
    denemeHam = document.createElement("canvas");
  }
  denemeHam.width = genislik;
  denemeHam.height = yukseklik;
  denemeHam.getContext("2d").drawImage(kaynak, 0, 0, genislik, yukseklik);
  tuval.width = genislik;
  tuval.height = yukseklik;
  tuval.getContext("2d").drawImage(denemeHam, 0, 0);
  tuval.hidden = false;
  document.getElementById("deneme-bos").hidden = true;
  var analiz = document.getElementById("deneme-analiz");
  if (analiz) {
    analiz.disabled = false;
  }
  return true;
}

function denemeCek() {
  var video = document.getElementById("deneme-video");
  var dosya = document.getElementById("deneme-dosya");
  var kaynak = video && video.videoWidth ? video : (dosya && !dosya.hidden && dosya.naturalWidth ? dosya : null);
  if (!denemeHamYaz(kaynak || {})) {
    return;
  }
  denemeYaz("Kare alındı. Analiz ediliyor.");
  denemeCoz();
}

function denemeCoz() {
  if (denemeSuruyor) {
    denemeYaz("Analiz sürüyor.");
    return;
  }
  if (!denemeHam || !denemeHam.width) {
    denemeYaz("Önce Çek ile kareyi al.");
    return;
  }
  denemeSuruyor = true;
  denemeYaz("Alınan kare analiz ediliyor.");
  denemeHam.toBlob(function (blob) {
    if (!blob) {
      denemeSuruyor = false;
      denemeYaz("Kare okunamadı.");
      return;
    }
    var istek = butunlesik.acik ? butunlesikIstek(blob) : Promise.resolve({
      method: "POST",
      body: blob,
      headers: { "Content-Type": "image/jpeg" }
    });
    istek.then(function (ayar) {
      return fetch("/api/kare", ayar);
    })
      .then(function (yanit) { return yanit.json(); })
      .then(function (sonuc) {
        denemeSuruyor = false;
        if (!sonuc || sonuc.hata) {
          denemeYaz("Analiz yapılamadı. Model bu bilgisayarda çalışmadı.");
          return;
        }
        sonDeneme = sonuc;
        denemeKutuCiz(sonuc);
        adaylarCiz();
        jsonCiz();
        if (butunlesik.acik && sonuc.gozlem && sonuc.karar) {
          butunlesikUygula(sonuc);
        } else {
          denemeListeCiz(sonuc);
        }
      })
      .catch(function () {
        denemeSuruyor = false;
        denemeYaz("Analiz servisine ulaşılamadı. Sayfayı sunucu adresinden aç.");
      });
  }, "image/jpeg", 0.85);
}

function dolulukCiz() {
  var kok = document.getElementById("doluluk-alan");
  if (!kok) {
    return;
  }
  var adlar = { S1: "Mil", B1: "Rulman", W1: "Pul", C1: "Segman", K1: "Kapak" };
  kok.innerHTML = ["S1", "B1", "W1", "C1", "K1"].map(function (yuva) {
    return "<label>" + adlar[yuva] + " görünürlük<select data-gorunur=\"" + yuva + "\"><option value=\"VISIBLE\">görünür</option><option value=\"UNKNOWN\">bilinmiyor</option><option value=\"OCCLUDED\">örtülü</option></select>Doluluk<select data-doluluk=\"" + yuva + "\"><option value=\"\">kanıt yok</option><option value=\"EMPTY\">boş</option><option value=\"OCCUPIED\">dolu</option><option value=\"UNKNOWN\">bilinmiyor</option></select></label>";
  }).join("");
}

function butunlesikIstek(blob) {
  return new Promise(function (coz, red) {
    var okuyucu = new FileReader();
    okuyucu.onload = function () {
      var metin = String(okuyucu.result || "");
      var b64 = metin.indexOf(",") >= 0 ? metin.split(",")[1] : metin;
      var gorunur = {};
      var doluluk = {};
      document.querySelectorAll("[data-gorunur]").forEach(function (alan) {
        gorunur[alan.getAttribute("data-gorunur")] = alan.value;
      });
      document.querySelectorAll("[data-doluluk]").forEach(function (alan) {
        if (alan.value) {
          doluluk[alan.getAttribute("data-doluluk")] = alan.value;
        }
      });
      var modAlan = document.getElementById("butunlesik-mod");
      var olayAlan = document.getElementById("butunlesik-olay");
      var govde = {
        goruntu_b64: b64,
        mod: modAlan ? modAlan.value : "representative",
        visibility: gorunur,
        occupancy: doluluk,
        olay: olayAlan ? olayAlan.value : "OBSERVE",
        yeni_oturum: butunlesik.yeniOturum === true
      };
      butunlesik.yeniOturum = false;
      coz({
        method: "POST",
        body: JSON.stringify(govde),
        headers: { "Content-Type": "application/json" }
      });
    };
    okuyucu.onerror = function () { red(new Error("kare")); };
    okuyucu.readAsDataURL(blob);
  });
}

function butunlesikUygula(paket) {
  durum.canliKaynak = true;
  durum.temsil = paket.temsil === true;
  durum.uretim = paket.uretim === true;
  durum.cikarim = paket.cikarim_yapildi === true;
  durum.baglanti = true;
  durum.eski = false;
  durum.gozlem = paket.gozlem || null;
  durum.karar = paket.karar || null;
  durum.recovery = paket.kurtarma ? paket.kurtarma.mesaj : null;
  durum.kurtarmaNeden = paket.kurtarma ? paket.kurtarma.neden : null;
  durum.dogrulama = paket.dogrulama ? paket.dogrulama.mesaj : null;
  durum.dogrulamaNeden = paket.dogrulama ? paket.dogrulama.neden : null;
  durum.dama = paket.dama || null;
  durum.adg = paket.adg || null;
  durum.recete = durum.recete;
  var kodlar = (paket.karar && paket.karar.error_codes) || [];
  var plan = paket.kurtarma && paket.kurtarma.mesaj ? paket.kurtarma.mesaj.status : (paket.kurtarma && paket.kurtarma.neden) || "kayıt yok";
  var dogrulama = paket.dogrulama && paket.dogrulama.mesaj ? paket.dogrulama.mesaj.result : (paket.dogrulama && paket.dogrulama.neden) || "kanıt bekleniyor";
  denemeYaz((paket.temsil ? "Temsilî zincir. " : "Üretim kapısı. ") + "Kodlar: " + (kodlar.length ? kodlar.join(", ") : "yok") + ". Plan: " + plan + ". Verify: " + dogrulama + ".");
  ciz();
}

function denemeKutuCiz(sonuc) {
  var tuval = document.getElementById("deneme-tuval");
  var ctx = tuval.getContext("2d");
  if (denemeHam) {
    tuval.width = denemeHam.width;
    tuval.height = denemeHam.height;
    ctx.drawImage(denemeHam, 0, 0);
  }
  ctx.lineWidth = Math.max(2, Math.round(tuval.width / 240));
  ctx.font = Math.max(14, Math.round(tuval.width / 48)) + "px sans-serif";
  (sonuc.parcalar || []).forEach(function (parca) {
    var kutu = parca.bbox || [];
    var zayif = parca.confidence < 0.25;
    ctx.strokeStyle = zayif ? "#ffc071" : "#58efbb";
    ctx.fillStyle = zayif ? "#ffc071" : "#58efbb";
    ctx.strokeRect(kutu[0], kutu[1], kutu[2], kutu[3]);
    ctx.fillText((DENEME_AD[parca.name] || parca.name) + " " + Math.round(parca.confidence * 100) + "%", kutu[0], Math.max(16, kutu[1] - 6));
  });
  tuval.hidden = false;
  document.getElementById("deneme-bos").hidden = true;
}

function denemeListeCiz(sonuc) {
  var gorulen = {};
  (sonuc.parcalar || []).forEach(function (parca) {
    gorulen[parca.name] = parca;
  });
  var satirlar = ["shaft", "bearing", "washer", "circlip", "cover"].map(function (ad) {
    var parca = gorulen[ad];
    if (!parca) {
      return "<li class=\"notr\" data-sinif=\"" + ad + "\">" + parcaGorsel({ class_name: ad }) + "<span><strong>" + DENEME_AD[ad] + "</strong><small>bu karede görülmedi · eksik sayılmadı</small></span>" + cip("görülmedi", "notr") + "</li>";
    }
    var zayif = parca.confidence < 0.25;
    return "<li class=\"" + (zayif ? "uyari" : "olumlu") + "\" data-sinif=\"" + ad + "\">" + parcaGorsel({ class_name: ad }) + "<span><strong>" + DENEME_AD[ad] + "</strong><small>görüldü" + (zayif ? " · düşük güven" : "") + "</small></span>" + cip("%" + Math.round(parca.confidence * 100), zayif ? "uyari" : "olumlu") + "</li>";
  }).join("");
  var html = "<p class=\"bos\">Bu kare analizi. Montaj kararı değildir.</p><ul class=\"liste parca-kontrol\">" + satirlar + "</ul>";
  ["durumlar", "durumlar-ozet"].forEach(function (id) {
    var kok = document.getElementById(id);
    if (kok && !durum.karar) {
      kok.innerHTML = html;
    }
  });
  var ozet = document.getElementById("hata-ozet");
  if (ozet && !durum.karar) {
    var adet = (sonuc.parcalar || []).length;
    ozet.innerHTML = "<h2>Kare analizi</h2><p>" + adet + " parça görüldü.</p><p class=\"bos\">Görülmeyen parça eksik kabul edilmez. E01–E04 bu kareden üretilmedi.</p>";
  }
  denemeYaz(adetYazi(sonuc));
  sahneCiz();
}

function adetYazi(sonuc) {
  var adlar = (sonuc.parcalar || []).map(function (parca) {
    return DENEME_AD[parca.name] || parca.name;
  });
  if (!adlar.length) {
    var en = (sonuc.en_iyi || []).slice().sort(function (a, b) { return b.confidence - a.confidence; })[0];
    if (en) {
      return "Model baktı. En yüksek " + (DENEME_AD[en.name] || en.name) + " %" + Math.round(en.confidence * 100) + ". Kutu çizecek kadar güven yok.";
    }
    return "Model baktı. Bu karede parça kutusu çıkmadı.";
  }
  return "Tanındı: " + adlar.join(", ") + ". Görülmeyen parça eksik sayılmadı.";
}

function kameraCiz() {
  var kok = document.getElementById("kamera");
  var gozlem = durum.gozlem;
  var sahneNot = document.getElementById("sahne-not");
  if (sahneNot) {
    sahneNot.textContent = !gozlem
      ? "Görsel temsilî patlatılmış montajdır. Kayıttaki kare değildir."
      : goruntuAdresi((gozlem.image || {}).path)
        ? "Kayıttaki görüntü. Kutular yalnız kayıttaki tespitlerden çizilir."
        : "Kayıtta kare yolu yok. Fotoğraf temsilî parça setidir.";
  }
  if (!gozlem) {
    var kaynakBos = document.getElementById("kamera-kaynak");
    if (kaynakBos) {
      kaynakBos.textContent = "";
    }
    kok.innerHTML = "<div class=\"kare bos-kare\"><img class=\"kare-foto\" alt=\"Mil, rulman, pul, segman ve kapağın patlatılmış görünümü\" src=\"gorsel/patlatilmis.png\"></div>";
    return;
  }
  var goruntu = gozlem.image || {};
  var genislik = sayi(goruntu.width) ? goruntu.width : null;
  var yukseklik = sayi(goruntu.height) ? goruntu.height : null;
  var olcu = genislik && yukseklik ? genislik + " × " + yukseklik : "görüntü ölçüsü yok";
  var adres = goruntuAdresi(goruntu.path);
  var kutuHtml = "";
  var foto = "<img class=\"kare-foto\" alt=\"Mil, rulman, pul, segman ve kapak\" src=\"gorsel/parca-seti.png\">";
  var not = "Kayıtta kare yolu yok. Fotoğraf parça setidir, bu karenin kendisi değildir.";
  if (adres) {
    foto = "<img class=\"kare-foto kayit\" alt=\"\" src=\"" + kacis(adres) + "\">";
    not = "Kayıttaki görüntü.";
    (gozlem.parts || []).forEach(function (parca) {
      if (!kutuGecerli(parca.bbox) || !genislik || !yukseklik) {
        return;
      }
      var kutu = parca.bbox;
      var sinif = kutuSinifi(parca.part_id);
      var vurgu = parcaVurgulu(parca.part_id) ? " vurgu" : "";
      kutuHtml += "<div class=\"kutu " + sinif + vurgu + "\" style=\"left:" + yuzde(kutu[0], genislik) + ";top:" + yuzde(kutu[1], yukseklik) + ";width:" + yuzde(kutu[2], genislik) + ";height:" + yuzde(kutu[3], yukseklik) + "\"><span>" + kacis(parcaAdi(parca)) + "</span></div>";
    });
  }
  var kaynak = document.getElementById("kamera-kaynak");
  if (kaynak) {
    kaynak.textContent = kaynakYaz(gozlem.source) + " · " + degerYaz(gozlem.frame_id);
  }
  kok.innerHTML = "<div class=\"kare\" style=\"aspect-ratio:" + (genislik && yukseklik ? genislik + " / " + yukseklik : "16 / 9") + "\">" + foto + "<p class=\"kare-not\">" + kacis(not) + " " + kacis(olcu) + "</p>" + kutuHtml + "</div>";
}

function goruntuAdresi(yol) {
  if (!yol || typeof yol !== "string") {
    return "";
  }
  var temiz = yol.replace(/\\/g, "/");
  if (/^[a-z]+:/i.test(temiz) || temiz.indexOf("..") !== -1) {
    return "";
  }
  temiz = temiz.replace(/^\/+/, "");
  if (!/\.(png|jpe?g|webp)$/i.test(temiz)) {
    return "";
  }
  return "/goruntu/" + temiz.split("/").filter(Boolean).map(encodeURIComponent).join("/");
}

function parcaGorsel(parca) {
  var yol = parca && PARCA_GORSEL[parca.class_name];
  return yol ? "<img class=\"parca-gorsel\" alt=\"\" src=\"" + yol + "\">" : "";
}

function parcalarCiz() {
  var gozlem = durum.gozlem;
  if (!gozlem) {
    document.getElementById("parcalar").innerHTML = "<p class=\"bos\">Algı kaydı yok.</p>";
    return;
  }
  var satirlar = (gozlem.parts || []).map(function (parca) {
    return "<tr><td>" + parcaGorsel(parca) + kacis(parcaAdi(parca)) + "</td><td>" + kacis(degerYaz(parca.part_id)) + "</td><td>" + kacis(gorunurlukYaz(parca.visibility)) + "</td><td>" + kacis(kutuYaz(parca.bbox)) + "</td><td>" + kacis(guvenYaz(parca.confidence)) + "</td><td>" + kacis(olcuYaz(parca.gap_mm)) + "</td></tr>";
  }).join("");
  document.getElementById("parcalar").innerHTML = satirlar
    ? "<table class=\"tablo\"><thead><tr><th>Parça</th><th>Kimlik</th><th>Görünürlük</th><th>Kutu</th><th>Güven</th><th>Boşluk</th></tr></thead><tbody>" + satirlar + "</tbody></table>"
    : "<p class=\"bos\">Parça listesi boş.</p>";
}

function gozlemParcasi(partId) {
  return ((durum.gozlem && durum.gozlem.parts) || []).filter(function (parca) {
    return parca.part_id === partId;
  })[0] || null;
}

function kanitYetersizMi(parca) {
  if (!parca) {
    return false;
  }
  return parca.assembly_state === "UNKNOWN" || parca.visibility === "UNKNOWN" || parca.visibility === "OCCLUDED";
}

function parcaVurgulu(partId) {
  return ((durum.karar && durum.karar.findings) || []).some(function (bulgu) {
    return bulgu.part_id === partId && (!seciliKod || bulgu.error_code === seciliKod);
  });
}

function durumSatiri(parca) {
  var yetersiz = kanitYetersizMi(parca);
  var belirsiz = parca.assembly_state === "UNKNOWN" || parca.visibility === "UNKNOWN" || parca.visibility === "OCCLUDED";
  var sinif = yetersiz || belirsiz ? "uyari" : parca.assembly_state === "FULL" ? "olumlu" : parca.assembly_state === "PARTIAL" ? "uyari" : parca.assembly_state === "MISSING" ? "hata" : "notr";
  var etiket = yetersiz ? "kanıt yetersiz" : montajYaz(parca.assembly_state);
  var not = yetersiz ? " · kanıt yetersiz, eksik sayılmadı" : (belirsiz ? " · doğrulanmış sayılmaz" : "");
  var vurgu = parcaVurgulu(parca.part_id) ? " vurgu" : "";
  return "<li class=\"" + sinif + vurgu + "\" data-sinif=\"" + kacis(parca.class_name || "") + "\">" + parcaGorsel(parca) + "<span><strong>" + kacis(parcaAdi(parca)) + "</strong><small>" + kacis(PARCA_ALT[parca.class_name] || gorunurlukYaz(parca.visibility)) + not + "</small></span>" + cip(etiket, sinif) + "</li>";
}

function bosParcaListesi() {
  return "<p class=\"bos\">Karar kaydı yok. Montaj durumu üretilmedi.</p><ul class=\"liste parca-kontrol\">" + ["shaft", "bearing", "washer", "circlip", "cover"].map(function (ad) {
    return "<li class=\"notr\" data-sinif=\"" + ad + "\">" + parcaGorsel({ class_name: ad }) + "<span><strong>" + PARCA_ADLARI[ad] + "</strong><small>" + PARCA_ALT[ad] + "</small></span>" + cip("kayıt yok", "notr") + "</li>";
  }).join("") + "</ul>";
}

function durumlarCiz() {
  var html;
  var karar = durum.karar;
  if (!karar) {
    html = bosParcaListesi();
  } else if (!(karar.parts || []).length) {
    html = "<p class=\"bos\">Kararda parça durumu yok.</p>";
  } else {
    html = "<ul class=\"liste parca-kontrol\">" + karar.parts.map(durumSatiri).join("") + "</ul>";
  }
  ["durumlar", "durumlar-ozet"].forEach(function (id) {
    var kok = document.getElementById(id);
    if (kok) {
      kok.innerHTML = html;
    }
  });
}

function hataOzetCiz() {
  var kok = document.getElementById("hata-ozet");
  if (!kok) {
    return;
  }
  if (!durum.karar) {
    kok.innerHTML = "<h2>Denetim sonucu</h2><p class=\"bos\">Karar kaydı yok. Hata uydurulmadı.</p>";
    return;
  }
  var risk = durum.karar.risk;
  var sinif = risk === "FAULTY" || risk === "RISKY" ? "hata" : risk === "UNVERIFIED" ? "uyari" : risk === "VALID" ? "olumlu" : "notr";
  var kodlar = ["E01", "E02", "E03", "E04"];
  var kayitli = durum.karar.error_codes || [];
  var dugmeler = kodlar.map(function (kod) {
    var varMi = kayitli.indexOf(kod) >= 0;
    return "<button type=\"button\" class=\"kod" + (seciliKod === kod ? " aktif" : "") + "\" data-kod=\"" + kod + "\">" + kod + (varMi ? "" : " · yok") + "</button>";
  }).join("");
  var bulgular = (durum.karar.findings || []).filter(function (bulgu) {
    return !seciliKod || bulgu.error_code === seciliKod;
  });
  var aciklama = bulgular.length
    ? bulgular.map(function (bulgu) {
      return "<p><b>" + kacis(degerYaz(bulgu.error_code)) + " · " + kacis(parcaAdi({ part_id: bulgu.part_id, class_name: String(bulgu.part_id || "").replace(/_\d+$/, "") })) + "</b><br>" + kacis(degerYaz(bulgu.explanation)) + "</p>";
    }).join("")
    : "<p class=\"bos\">" + (seciliKod ? "Bu kayıtta " + seciliKod + " yok." : "Bu kararda bulgu yok.") + "</p>";
  var plan = "Düzeltme kaydı yok.";
  var adimlar = "";
  if (durum.recovery) {
    plan = durum.recovery.status === "PLAN_FOUND"
      ? "Plan bulundu. Uygulanmadı."
      : degerYaz(durum.recovery.status);
    if (durum.recovery.status === "PLAN_FOUND" && (durum.recovery.ordered_actions || []).length) {
      adimlar = "<ol class=\"liste\">" + durum.recovery.ordered_actions.map(function (adim) {
        return "<li>" + kacis(String(adim.step)) + ". " + kacis(EYLEM[adim.action] || adim.action) + " · " + kacis(parcaAdi({ part_id: adim.part_id, class_name: String(adim.part_id || "").replace(/_\d+$/, "") })) + "</li>";
      }).join("") + "</ol>";
    }
  } else if (durum.kurtarmaNeden) {
    plan = nedenYaz(durum.kurtarmaNeden);
  }
  var dogrulama = alan(durum.dogrulama, "result");
  var dogrulamaYazi = !durum.dogrulama
    ? (durum.dogrulamaNeden ? nedenYaz(durum.dogrulamaNeden) : "Yeniden kontrol kaydı yok.")
    : (dogrulama === "SUCCESS" && !gercekBasariMi() ? "Temsilî sonuç. Gerçek montaj başarısı değil." : degerYaz(dogrulama));
  if (durum.dogrulama && durum.dogrulamaNeden) {
    dogrulamaYazi += " · " + nedenYaz(durum.dogrulamaNeden);
  }
  kok.innerHTML = "<h2>Denetim sonucu</h2><p>" + cip(riskYaz(risk), sinif) + "</p><div class=\"kodlar\">" + dugmeler + "</div>" + aciklama + "<div class=\"kv\"><span>Düzeltme planı</span><b>" + kacis(plan) + "</b></div>" + adimlar + "<div class=\"kv\"><span>Doğrulama</span><b>" + kacis(dogrulamaYazi) + "</b></div>";
}

function sahneCiz() {
  Array.prototype.forEach.call(document.querySelectorAll("[data-parca-sec]"), function (kart) {
    kart.classList.toggle("sec", kart.getAttribute("data-parca-sec") === seciliParca);
  });
  Array.prototype.forEach.call(document.querySelectorAll("#durumlar-ozet [data-sinif]"), function (satir) {
    satir.classList.toggle("secili", satir.getAttribute("data-sinif") === seciliParca);
  });
}

function damaCiz() {
  var kok = document.getElementById("dama");
  if (!kok) {
    return;
  }
  var kayit = durum.dama;
  if (!kayit) {
    kok.innerHTML = "<p class=\"bos\">DAMA kaydı yok.</p>";
    return;
  }
  var gecmis = kayit.history || [];
  var liste = gecmis.map(function (satir, sira) {
    return "<li>" + kacis(String(sira + 1)) + " · " + kacis(degerYaz(satir.decision_point_id)) + " · " + kacis(degerYaz(satir.event_type)) + " · " + kacis(zamanYaz(satir.timestamp_ms)) + "</li>";
  }).join("");
  kok.innerHTML = "<div class=\"meta\"><div><span>Oturum</span><strong>" + kacis(degerYaz(kayit.session_id)) + "</strong></div><div><span>Durum</span><strong>" + kacis(degerYaz(kayit.session_status)) + "</strong></div></div>" + (liste ? "<ul class=\"liste\">" + liste + "</ul>" : "<p class=\"bos\">İşlenmiş karar noktası yok.</p>");
}

function adgCiz() {
  var kok = document.getElementById("adg");
  if (!kok) {
    return;
  }
  var kayit = durum.adg;
  if (!kayit) {
    kok.innerHTML = "<p class=\"bos\">ADG kaydı yok.</p>";
    return;
  }
  var kenarlar = kayit.kenarlar || [];
  var beklenen = kayit.beklenen_parcalar || [];
  var liste = kenarlar.map(function (kenar) {
    return "<li>" + kacis(degerYaz(kenar.once)) + " → " + kacis(degerYaz(kenar.sonra)) + "</li>";
  }).join("");
  var parcalar = beklenen.map(function (kimlik) {
    return "<li>" + kacis(degerYaz(kimlik)) + "</li>";
  }).join("");
  kok.innerHTML = (liste ? "<p>Bağımlılıklar</p><ul class=\"liste\">" + liste + "</ul>" : "<p class=\"bos\">Doğrulanmış bağımlılık kenarı yok.</p>") + (parcalar ? "<p>Beklenen parçalar</p><ul class=\"liste\">" + parcalar + "</ul>" : "<p class=\"bos\">Doğrulanmış beklenen parça yok.</p>");
}

function baglantiCiz() {
  var ozet = document.getElementById("baglanti-ozet");
  if (!ozet) {
    return;
  }
  if (durum.baglanti === false) {
    ozet.textContent = "Bağlantı kesildi";
    ozet.className = "rozet hata";
    return;
  }
  if (durum.eski) {
    ozet.textContent = "Eski kayıt";
    ozet.className = "rozet uyari";
    return;
  }
  var yuklu = [durum.gozlem, durum.karar, durum.recovery, durum.dogrulama].filter(Boolean).length;
  ozet.className = "rozet notr";
  if (butunlesik.acik && durum.cikarim) {
    ozet.textContent = yuklu ? yuklu + "/4 mesaj yüklü · çıkarım yapıldı" : "Çıkarım kaydı yok";
    return;
  }
  ozet.textContent = yuklu ? yuklu + "/4 mesaj yüklü · çıkarım yok" : "Bağlantı kaydı yok";
}

function ozetCiz() {
  var kodlar = (durum.karar && durum.karar.error_codes) || [];
  var rozet = document.getElementById("hata-sayisi");
  if (rozet) {
    rozet.hidden = !kodlar.length;
    rozet.textContent = kodlar.length ? String(kodlar.length) : "";
  }
  var risk = alan(durum.karar, "risk");
  var riskSinif = risk === "FAULTY" || risk === "RISKY" ? "hata" : risk === "UNVERIFIED" ? "uyari" : risk === "VALID" ? "olumlu" : "";
  var parcaSayisi = durum.gozlem ? String((durum.gozlem.parts || []).length) : "kayıt yok";
  var dogrulama = alan(durum.dogrulama, "result");
  var dogrulamaSinif = !dogrulama ? "" : dogrulama === "FAILED" ? "hata" : dogrulama === "SUCCESS" && gercekBasariMi() ? "olumlu" : "uyari";
  var islem = durum.recovery && (durum.recovery.operation_count === 0 || durum.recovery.operation_count) ? String(durum.recovery.operation_count) : "kayıt yok";
  var fps = alan(durum.gozlem, "fps");
  document.getElementById("kpi").innerHTML = [
    kpi("Denetim", durum.karar ? riskYaz(risk) : "kayıt yok", riskSinif),
    kpi("Parça", parcaSayisi),
    kpi("Verify", dogrulama ? String(dogrulama) : "kayıt yok", dogrulamaSinif),
    kpi("İşlem", islem),
    kpi("FPS", sayi(fps) ? String(fps) : "kayıt yok"),
    kpi("O1", "kayıt yok")
  ].join("");
  halkaCiz();
  izlemeCiz();
  ilerlemeCiz();
}

function halkaCiz() {
  var halka = document.getElementById("halka");
  var deger = document.getElementById("halka-deger");
  var alt = document.getElementById("halka-alt");
  if (!halka || !deger || !alt) {
    return;
  }
  var parcalar = (durum.karar && durum.karar.parts) || [];
  var tam = parcalar.filter(function (parca) {
    return parca.assembly_state === "FULL" && parca.visibility === "VISIBLE";
  }).length;
  if (!parcalar.length) {
    halka.style.setProperty("--dolu", "0%");
    deger.textContent = "—";
    alt.textContent = "kayıt yok";
    return;
  }
  halka.style.setProperty("--dolu", Math.round(tam / parcalar.length * 100) + "%");
  deger.textContent = tam + " / " + parcalar.length;
  alt.textContent = "tam ve görünür";
}

function izlemeCiz() {
  var kok = document.getElementById("izleme");
  if (!kok) {
    return;
  }
  var bulgular = (durum.karar && durum.karar.findings) || [];
  if (!durum.karar) {
    kok.innerHTML = "";
    return;
  }
  if (!bulgular.length) {
    kok.innerHTML = "<p class=\"bos\">Bu kararda bulgu yok.</p>";
    return;
  }
  kok.innerHTML = bulgular.map(function (bulgu) {
    return "<div class=\"iz-satir\"><span>" + kacis(degerYaz(bulgu.error_code)) + "</span><strong>" + kacis(degerYaz(bulgu.part_id)) + "</strong><em>" + kacis(degerYaz(bulgu.explanation)) + "</em></div>";
  }).join("");
}

function kpi(etiket, deger, sinif) {
  return "<article class=\"kpi-kart " + (sinif || "") + "\"><span>" + kacis(etiket) + "</span><strong>" + kacis(deger) + "</strong></article>";
}

function ilerlemeCiz() {
  var kok = document.getElementById("ilerleme");
  var parcalar = (durum.karar && durum.karar.parts) || [];
  if (!parcalar.length) {
    kok.innerHTML = "";
    return;
  }
  var tam = parcalar.filter(function (parca) {
    return parca.assembly_state === "FULL" && parca.visibility === "VISIBLE";
  }).length;
  var cubuklar = parcalar.map(function (parca) {
    var sinif = parca.assembly_state === "FULL" && parca.visibility === "VISIBLE"
      ? "olumlu"
      : (parca.assembly_state === "MISSING" || parca.assembly_state === "FAULTY") && parca.visibility === "VISIBLE" && !kanitYetersizMi(parca)
        ? "hata"
        : "uyari";
    return "<span class=\"" + sinif + "\" title=\"" + kacis(parcaAdi(parca)) + "\"></span>";
  }).join("");
  kok.innerHTML = "<p class=\"bos\">Tam ve görünür parça: " + tam + " / " + parcalar.length + ". UNKNOWN ve örtülü parça tamam sayılmaz.</p><div class=\"adimlar\">" + cubuklar + "</div>";
}

function kutuSinifi(partId) {
  var parcalar = (durum.karar && durum.karar.parts) || [];
  var bulunan = null;
  parcalar.forEach(function (parca) {
    if (parca.part_id === partId) {
      bulunan = parca;
    }
  });
  if (!bulunan) {
    return "";
  }
  if (bulunan.assembly_state === "UNKNOWN" || bulunan.visibility === "OCCLUDED" || bulunan.visibility === "UNKNOWN") {
    return "belirsiz";
  }
  if (bulunan.assembly_state === "FULL") {
    return "tam";
  }
  if (bulunan.assembly_state === "PARTIAL") {
    return "kismi";
  }
  if (bulunan.assembly_state === "MISSING") {
    return "yok";
  }
  return "";
}

function gercekBasariMi() {
  if (durum.canliKaynak) {
    return false;
  }
  var kaynak = alan(durum.gozlem, "source");
  var recete = durum.recete || {};
  var dogrulama = recete.verification || {};
  return kaynak === "camera" && recete.role === "production" && dogrulama.status === "VERIFIED" && recete.production_plan_allowed === true;
}

function planDurumYaz(durumKodu) {
  if (durumKodu === "PLAN_FOUND") {
    return "plan bulundu";
  }
  if (durumKodu === "NO_VALID_PLAN") {
    return "geçerli plan yok";
  }
  if (durumKodu === "NOT_REQUIRED") {
    return "plan gerekmedi";
  }
  return "durum yok";
}

function parcaAdi(parca) {
  var ad = PARCA_ADLARI[parca.class_name] || parca.class_name || "parça";
  return ad;
}

function montajYaz(kod) {
  return MONTAJ[kod] || "durum yok";
}

function riskYaz(kod) {
  return RISK[kod] || "risk kaydı yok";
}

function eylemYaz(kod) {
  return EYLEM[kod] || degerYaz(kod);
}

function gorunurlukYaz(kod) {
  if (kod === "VISIBLE") {
    return "görünür";
  }
  if (kod === "OCCLUDED") {
    return "örtülü";
  }
  if (kod === "UNKNOWN") {
    return "bilinmiyor";
  }
  return "görünürlük yok";
}

function kaynakYaz(kod) {
  if (kod === "camera") {
    return "kamera";
  }
  if (kod === "representative") {
    return "temsilî";
  }
  return "kaynak yok";
}

function kutuYaz(kutu) {
  if (!kutuGecerli(kutu)) {
    return "kutu yok";
  }
  return kutu.join(", ");
}

function kutuGecerli(kutu) {
  return Array.isArray(kutu) && kutu.length === 4 && kutu.every(sayi);
}

function guvenYaz(deger) {
  return sayi(deger) ? String(deger) : "güven yok";
}

function olcuYaz(deger) {
  return sayi(deger) ? deger + " mm" : "ölçü yok";
}

function zamanYaz(deger) {
  return sayi(deger) || deger === 0 ? deger + " ms" : "zaman yok";
}

function degerYaz(deger) {
  return deger === 0 || deger ? String(deger) : "yok";
}

function sayi(deger) {
  return typeof deger === "number" && isFinite(deger);
}

function yuzde(parca, tum) {
  return (parca / tum * 100) + "%";
}

function cip(yazi, sinif) {
  return "<span class=\"cip " + sinif + "\">" + kacis(yazi) + "</span>";
}

function alan(kayit, ad) {
  return kayit && kayit[ad] !== undefined ? kayit[ad] : null;
}

function elleMod() {
  canliDurdur();
  durum.canliKaynak = false;
  durum.temsil = false;
  durum.uretim = false;
  durum.cikarim = false;
  durum.eski = false;
  durum.baglanti = null;
  durum.kurtarmaNeden = null;
  durum.dogrulamaNeden = null;
}

function canliDegistir() {
  if (canli.acik) {
    canliDurdur();
    notYaz("Canlı izleme durdu. Elle yükleme duruyor.");
    ciz();
    return;
  }
  canli.acik = true;
  document.getElementById("canli-izle").textContent = "Durdur";
  document.body.classList.add("denetimde");
  canliCek();
  canli.zamanlayici = setInterval(canliCek, 2000);
}

function canliDurdur() {
  canli.acik = false;
  if (canli.zamanlayici) {
    clearInterval(canli.zamanlayici);
    canli.zamanlayici = null;
  }
  var dugme = document.getElementById("canli-izle");
  if (dugme) {
    dugme.textContent = "Denetimi başlat";
  }
  document.body.classList.remove("denetimde");
}

function canliCek() {
  fetch("/api/durum", { cache: "no-store" })
    .then(function (yanit) {
      if (!yanit.ok) {
        throw new Error("yok");
      }
      return yanit.json();
    })
    .then(canliUygula)
    .catch(function () {
      durum.baglanti = false;
      notYaz("Bağlantı kesildi. Son başarılı kayıt ekranda duruyor.");
      ciz();
    });
}

function canliUygula(paket) {
  if (!paket || paket.hata === "kismi_json" || paket.hata === "gercek_cevap_sizintisi") {
    notYaz("Kısmi veya yasak kayıt okunmadı. Ekrandaki son tutarlı kayıt duruyor.");
    return;
  }
  if (paket.uyari === "kayit_yok") {
    durum.canliKaynak = true;
    durum.baglanti = true;
    notYaz("Canlı kayıt klasöründe mesaj yok. Ekrandaki son kayıt duruyor.");
    ciz();
    return;
  }
  durum.canliKaynak = true;
  durum.temsil = paket.temsil === true;
  durum.uretim = paket.uretim === true;
  durum.cikarim = paket.cikarim_yapildi === true;
  durum.baglanti = true;
  durum.eski = paket.eski === true;
  durum.gozlem = paket.gozlem || null;
  durum.karar = paket.karar || null;
  durum.recovery = paket.kurtarma ? paket.kurtarma.mesaj : null;
  durum.kurtarmaNeden = paket.kurtarma ? paket.kurtarma.neden : null;
  durum.dogrulama = paket.dogrulama ? paket.dogrulama.mesaj : null;
  durum.dogrulamaNeden = paket.dogrulama ? paket.dogrulama.neden : null;
  durum.dama = paket.dama || null;
  durum.adg = paket.adg || null;
  if (paket.uyari === "oturum_farkli" || paket.uyari === "karar_noktasi_farkli") {
    notYaz("Oturum veya karar noktası aynı değil. Ekran bunları birleştirmez.");
  } else if (paket.uyari === "kronoloji") {
    notYaz("Zaman sırası tutmuyor. Kayıt birleştirilmiş sonuç sayılmaz.");
  } else if (paket.uyari === "kayit_yok") {
    notYaz("Canlı kayıt klasöründe mesaj yok.");
  } else if (paket.eski) {
    notYaz("Eski kayıt. Yeni kayıt gelmedi.");
  } else if (butunlesik.acik && paket.cikarim_yapildi === true) {
    notYaz(paket.uretim ? "Üretim kapısı kaydı. Plan kapısı kapalıdır." : "Temsilî zincir kaydı. Fiziksel başarı değildir.");
  } else if (paket.temsil) {
    notYaz("Temsilî çalışma kaydı. Canlı çıkarım yapılmadı.");
  } else {
    notYaz("Yerel kayıt güncellendi. Çıkarım yapılmadı.");
  }
  ciz();
}

function kurtarmaBosMetin() {
  if (durum.kurtarmaNeden) {
    return "Recovery mesajı yok. Neden: " + nedenYaz(durum.kurtarmaNeden);
  }
  return "Recovery mesajı yok. Bu, fiziksel yolun bulunamadığı anlamına gelmez. Arama sınırı Recovery şemasına yazılmaz.";
}

function nedenYaz(kod) {
  if (kod === "arama_siniri") {
    return "arama sınırı. Bu, fiziksel yolun bulunamadığı anlamına gelmez.";
  }
  if (kod === "kanit_bekleniyor") {
    return "yeni kanıt bekleniyor. Plan uygulanmış düzeltme değildir.";
  }
  if (kod === "uretim_kapisi") {
    return "üretim kapısı kapalı.";
  }
  if (kod === "e03_kanit_yok") {
    return "E03 için erişim kanıtı yok. Geçerli plan üretilmedi.";
  }
  if (kod === "sira_kaniti_yok") {
    return "sıra kanıtı yok. Verify başarı yazmadı.";
  }
  if (kod === "hedef_zaten") {
    return "hedef zaten sağlanmış. Plan gerekmedi.";
  }
  if (kod === "belirsiz") {
    return "kanıt belirsiz. Karar doğrulanamadı.";
  }
  return String(kod);
}

function notYaz(yazi) {
  document.getElementById("yukleme-notu").textContent = yazi;
}

function kacis(yazi) {
  return String(yazi)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

var seciliKod = "";
var seciliParca = "";

Array.prototype.forEach.call(document.querySelectorAll("[data-tema]"), function (dugme) {
  dugme.addEventListener("click", function () {
    temaAyarla(dugme.getAttribute("data-tema"));
  });
});
Array.prototype.forEach.call(document.querySelectorAll("[data-kaydir]"), function (dugme) {
  dugme.addEventListener("click", function () {
    kaydir(dugme.getAttribute("data-kaydir"));
  });
});
Array.prototype.forEach.call(document.querySelectorAll("[data-adim]"), function (sekme) {
  sekme.addEventListener("click", function () {
    adimAc(sekme.getAttribute("data-adim"));
  });
});
Array.prototype.forEach.call(document.querySelectorAll("[data-parca-sec]"), function (kart) {
  kart.addEventListener("click", function () {
    var ad = kart.getAttribute("data-parca-sec");
    seciliParca = seciliParca === ad ? "" : ad;
    sahneCiz();
    if (seciliParca) {
      kaydir("montaj");
    }
  });
});
document.getElementById("istasyon").addEventListener("click", function (olay) {
  var sayfa = olay.target.closest("[data-istasyon]");
  if (sayfa) {
    seciliIstasyon = Number(sayfa.getAttribute("data-istasyon"));
    istasyonCiz();
    return;
  }
  if (!olay.target.closest("[data-istasyon-git]")) {
    return;
  }
  var s = ISTASYONLAR[seciliIstasyon];
  if (s.kaydir) {
    kaydir(s.kaydir);
    return;
  }
  ekranAc(s.ekran);
  adimAc(s.adim);
});
document.getElementById("deneme-bos").addEventListener("click", function () {
  document.getElementById("deneme-dosya-sec").click();
});
document.getElementById("analizi-incele").addEventListener("click", function () {
  adimAc("analiz");
});
document.getElementById("kare-json").addEventListener("click", function () {
  if (!sonDeneme) {
    return;
  }
  var adres = URL.createObjectURL(new Blob([JSON.stringify(sonDeneme, null, 2)], { type: "application/json" }));
  var bag = document.createElement("a");
  bag.href = adres;
  bag.download = "kare-analizi.json";
  document.body.appendChild(bag);
  bag.click();
  bag.remove();
  setTimeout(function () { URL.revokeObjectURL(adres); }, 1000);
});
document.getElementById("json-sec").addEventListener("change", jsonCiz);
document.getElementById("json-kopyala").addEventListener("click", function () {
  var kayit = jsonKaydi();
  if (!kayit || !navigator.clipboard) {
    notYaz(kayit ? "Tarayıcı panoya yazmaya izin vermedi." : "Kopyalanacak kayıt yok.");
    return;
  }
  navigator.clipboard.writeText(JSON.stringify(kayit, null, 2)).then(function () {
    notYaz("JSON panoya kopyalandı.");
  }, function () {
    notYaz("Tarayıcı panoya yazmaya izin vermedi.");
  });
});

temaAyarla(document.documentElement.getAttribute("data-theme"));
istasyonCiz();
ciz();
