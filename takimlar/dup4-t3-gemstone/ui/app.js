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
  eski: false,
  baglanti: null
};

var canli = { acik: false, zamanlayici: null };

var PARCA_ADLARI = {
  shaft: "Mil",
  bearing: "Rulman",
  washer: "Pul",
  circlip: "Segman",
  cover: "Kapak"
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

var RECETE_BAYRAK = {
  sequence_verified: "Sıra",
  dependencies_verified: "Bağımlılık",
  access_verified: "Erişim",
  install_remove_verified: "Sökme ve takma",
  tolerances_measured: "Tolerans",
  close_preconditions_verified: "Kapatma"
};

var ORNEKLER = {
  gozlem: "../examples/observation.json",
  karar: "../examples/decision.json",
  recovery: "../examples/recovery.json",
  dogrulama: "../examples/verification.json",
  recete: "../configs/assembly_recipe.json"
};

document.getElementById("ornek-yukle").addEventListener("click", ornekleriYukle);
document.getElementById("canli-izle").addEventListener("click", canliDegistir);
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

ciz();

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
  oturumCiz();
  kameraCiz();
  parcalarCiz();
  durumlarCiz();
  predictCiz();
  detectCiz();
  damaCiz();
  adgCiz();
  planCiz();
  islemlerCiz();
  verifyCiz();
  receteCiz();
  baglantiCiz();
  ozetCiz();
}

var SAYFA = {
  genel: "Genel bakış",
  denetim: "Canlı denetim",
  karar: "Karar motoru",
  mcra: "Düzeltme",
  kayit: "Kayıtlar"
};

function ekranAc(ad) {
  Array.prototype.forEach.call(document.querySelectorAll("[data-gorunum]"), function (bolum) {
    bolum.hidden = bolum.getAttribute("data-gorunum") !== ad;
  });
  Array.prototype.forEach.call(document.querySelectorAll("[data-ekran]"), function (dugme) {
    dugme.className = "menu-oge" + (dugme.getAttribute("data-ekran") === ad ? " aktif" : "");
  });
  var baslik = document.getElementById("sayfa-baslik");
  if (baslik) {
    baslik.textContent = SAYFA[ad] || SAYFA.genel;
  }
  var blok = document.getElementById("kamera-blok");
  var yuva = document.getElementById(ad === "denetim" ? "kamera-yuvasi-denetim" : "kamera-yuvasi-genel");
  if (blok && yuva && blok.parentNode !== yuva) {
    yuva.appendChild(blok);
  }
}

function modCiz() {
  var mod = calismaModu();
  var oge = document.getElementById("mod");
  oge.textContent = mod.yazi;
  oge.className = "rozet " + mod.sinif;
}

function calismaModu() {
  if (durum.temsil) {
    return { yazi: "Temsilî çalışma", sinif: "temsil" };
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

function oturumCiz() {
  var satirlar = [
    ["Gözlem", durum.gozlem],
    ["Karar", durum.karar],
    ["Recovery", durum.recovery],
    ["Doğrulama", durum.dogrulama]
  ];
  var html = "";
  var oturumlar = [];
  var noktalar = [];
  satirlar.forEach(function (satir) {
    var kayit = satir[1];
    var oturum = degerYaz(alan(kayit, "session_id"));
    var nokta = degerYaz(alan(kayit, "decision_point_id"));
    var zaman = kayit ? zamanYaz(kayit.timestamp_ms) : "kayıt yok";
    if (kayit && kayit.session_id) {
      oturumlar.push(kayit.session_id);
    }
    if (kayit && kayit.decision_point_id) {
      noktalar.push(kayit.decision_point_id);
    }
    html += "<div><span>" + kacis(satir[0]) + "</span><strong>" + kacis(oturum) + "</strong><br>" + kacis(nokta) + "<br>" + kacis(zaman) + "</div>";
  });
  var uyari = "";
  if (benzersiz(oturumlar).length > 1 || benzersiz(noktalar).length > 1) {
    uyari = "<p class=\"cagri\">Yüklenen kayıtlarda oturum veya karar noktası aynı değil. Ekran bunları birleştirmez.</p>";
  }
  document.getElementById("oturum").innerHTML = uyari + "<div class=\"meta\">" + html + "</div>";
}

function kameraCiz() {
  var kok = document.getElementById("kamera");
  var gozlem = durum.gozlem;
  if (!gozlem) {
    var kaynakBos = document.getElementById("kamera-kaynak");
    if (kaynakBos) {
      kaynakBos.textContent = "";
    }
    kok.innerHTML = "<p class=\"bos\">Gözlem kaydı yok. Görüntü ve kutu uydurulmadı.</p>";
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
      kutuHtml += "<div class=\"kutu " + sinif + "\" style=\"left:" + yuzde(kutu[0], genislik) + ";top:" + yuzde(kutu[1], yukseklik) + ";width:" + yuzde(kutu[2], genislik) + ";height:" + yuzde(kutu[3], yukseklik) + "\"><span>" + kacis(parcaAdi(parca)) + "</span></div>";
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

var PARCA_GORSEL = {
  shaft: "gorsel/mil.png",
  bearing: "gorsel/rulman.png",
  washer: "gorsel/pul.png",
  circlip: "gorsel/segman.png",
  cover: "gorsel/kapak.png"
};

function parcaGorsel(parca) {
  var yol = PARCA_GORSEL[parca.class_name];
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

function durumlarCiz() {
  var karar = durum.karar;
  if (!karar) {
    document.getElementById("durumlar").innerHTML = "<p class=\"bos\">Karar kaydı yok. Montaj durumu üretilmedi.</p>";
    return;
  }
  var parcalar = karar.parts || [];
  if (!parcalar.length) {
    document.getElementById("durumlar").innerHTML = "<p class=\"bos\">Kararda parça durumu yok.</p>";
    return;
  }
  var html = parcalar.map(function (parca) {
    var belirsiz = parca.assembly_state === "UNKNOWN" || parca.visibility === "UNKNOWN" || parca.visibility === "OCCLUDED";
    var sinif = belirsiz ? "uyari" : parca.assembly_state === "FULL" ? "olumlu" : parca.assembly_state === "PARTIAL" ? "uyari" : parca.assembly_state === "MISSING" ? "hata" : "notr";
    return "<li class=\"" + sinif + "\">" + parcaGorsel(parca) + "<span><strong>" + kacis(parcaAdi(parca)) + "</strong> " + cip(montajYaz(parca.assembly_state), sinif) + " <span>" + kacis(gorunurlukYaz(parca.visibility)) + (belirsiz ? " · doğrulanmış sayılmaz" : "") + "</span></span></li>";
  }).join("");
  document.getElementById("durumlar").innerHTML = "<ul class=\"liste\">" + html + "</ul>";
}

function predictCiz() {
  var karar = durum.karar;
  if (!karar) {
    document.getElementById("predict").innerHTML = "<p class=\"bos\">Risk kaydı yok.</p>";
    return;
  }
  var risk = karar.risk;
  var sinif = risk === "FAULTY" || risk === "RISKY" ? "hata" : risk === "UNVERIFIED" ? "uyari" : risk === "VALID" ? "olumlu" : "notr";
  var engeller = (karar.blocked_actions || []).map(function (eylem) {
    return "<li>" + kacis(eylemYaz(eylem.action)) + " · " + kacis(degerYaz(eylem.part_id || eylem.region_id)) + "</li>";
  }).join("");
  document.getElementById("predict").innerHTML = "<p>" + cip(riskYaz(risk), sinif) + "</p>" + (engeller ? "<ul class=\"liste\">" + engeller + "</ul>" : "<p class=\"bos\">Engellenen işlem yok.</p>");
}

function detectCiz() {
  var karar = durum.karar;
  if (!karar) {
    document.getElementById("detect").innerHTML = "<p class=\"bos\">Hata kaydı yok.</p>";
    return;
  }
  var kodlar = karar.error_codes || [];
  var bulgular = karar.findings || [];
  if (!kodlar.length && !bulgular.length) {
    document.getElementById("detect").innerHTML = "<p class=\"bos\">Bu kararda hata kodu yok.</p>";
    return;
  }
  var liste = bulgular.map(function (bulgu) {
    return "<li><strong>" + kacis(degerYaz(bulgu.error_code)) + "</strong> " + kacis(degerYaz(bulgu.part_id)) + "<br>" + kacis(degerYaz(bulgu.explanation)) + "</li>";
  }).join("");
  var kodYazi = kodlar.length ? kodlar.map(kacis).join(", ") : "kod listesi boş";
  document.getElementById("detect").innerHTML = "<p>Kodlar: " + kodYazi + "</p><ul class=\"liste\">" + (liste || "<li>Açıklama yok.</li>") + "</ul>";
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

function planCiz() {
  var plan = durum.recovery;
  var kok = document.getElementById("plan");
  if (!plan) {
    kok.innerHTML = "<p class=\"cagri\">" + kacis(kurtarmaBosMetin()) + "</p>";
    return;
  }
  var durumYazi = planDurumYaz(plan.status);
  var cagri = "";
  if (plan.status === "PLAN_FOUND") {
    cagri = "<p class=\"cagri\">Plan bulundu. Bu, düzeltmenin uygulandığı anlamına gelmez. Uygulanmadı.</p>";
  } else if (plan.status === "NO_VALID_PLAN") {
    cagri = "<p class=\"cagri hata\">Geçerli plan yok. Bu etiket arama sınırı değildir.</p>";
  } else if (plan.status === "NOT_REQUIRED") {
    cagri = "<p class=\"cagri\">Kayıt, plan gerekmediğini söylüyor. Montajın tamamlandığı anlamına gelmez.</p>";
  } else {
    cagri = "<p class=\"cagri\">Plan durumu tanınmadı veya boş. Uygulanmış düzeltme gösterilmedi.</p>";
  }
  var hedefler = Object.keys(plan.target_state || {}).map(function (kimlik) {
    var hedef = plan.target_state[kimlik];
    return "<li>" + kacis(kimlik) + " · " + kacis(montajYaz(hedef)) + (hedef === "UNKNOWN" ? " · doğrulanmış sayılmaz" : "") + "</li>";
  }).join("");
  var kodlar = (plan.addressed_error_codes || []).map(kacis).join(", ") || "yok";
  kok.innerHTML = cagri + "<div class=\"meta\"><div><span>Durum</span><strong>" + kacis(durumYazi) + "</strong></div><div><span>Plan</span><strong>" + kacis(degerYaz(plan.plan_id)) + "</strong></div><div><span>Maliyet</span><strong>" + kacis(degerYaz(plan.cost_model)) + "</strong></div><div><span>Adreslenen kodlar</span><strong>" + kodlar + "</strong></div></div>" + (hedefler ? "<ul class=\"liste\">" + hedefler + "</ul>" : "<p class=\"bos\">Hedef durum yok.</p>");
}

function islemlerCiz() {
  var plan = durum.recovery;
  if (!plan) {
    document.getElementById("islemler").innerHTML = "<p class=\"bos\">İşlem listesi yok. Recovery mesajı bulunmuyor.</p>";
    return;
  }
  var adimlar = plan.ordered_actions || [];
  var sayiKaydi = plan.operation_count;
  var tutarsiz = typeof sayiKaydi === "number" && sayiKaydi !== adimlar.length;
  var liste = adimlar.map(function (adim) {
    return "<li><strong>" + kacis(degerYaz(adim.step)) + "</strong> " + kacis(eylemYaz(adim.action)) + " · " + kacis(degerYaz(adim.part_id || adim.region_id)) + (adim.description ? "<br>" + kacis(adim.description) : "") + "</li>";
  }).join("");
  var not = tutarsiz ? "<p class=\"cagri\">İşlem sayısı ile adım listesi aynı değil. Ekran sayıyı düzeltmedi.</p>" : "";
  document.getElementById("islemler").innerHTML = not + "<p>İşlem sayısı: " + kacis(sayiKaydi === 0 || sayiKaydi ? String(sayiKaydi) : "yok") + "</p>" + (liste ? "<ul class=\"liste\">" + liste + "</ul>" : "<p class=\"bos\">Sıralı işlem yok.</p>");
}

function verifyCiz() {
  var kayit = durum.dogrulama;
  if (!kayit) {
    var neden = durum.dogrulamaNeden ? nedenYaz(durum.dogrulamaNeden) : "Doğrulama kaydı yok. Sonuç üretilmedi.";
    document.getElementById("verify").innerHTML = "<p class=\"bos\">" + kacis(neden) + "</p>";
    return;
  }
  var sonuc = kayit.result;
  var metin = "Doğrulama sonucu kayıtta yok.";
  var sinif = "uyari";
  if (sonuc === "SUCCESS") {
    metin = gercekBasariMi()
      ? "Şema sonucu SUCCESS."
      : "Şema sonucu SUCCESS. Temsilî kayıt veya doğrulanmamış reçete gerçek montaj başarısı değildir. Yarışma skoru değildir.";
    sinif = gercekBasariMi() ? "olumlu" : "uyari";
  } else if (sonuc === "FAILED") {
    metin = "Şema sonucu FAILED. Çözülmemiş hata kodu kayıtta duruyor.";
    sinif = "hata";
  } else if (sonuc === "UNVERIFIED") {
    metin = "Şema sonucu UNVERIFIED. Doğrulanamadı. Kanıt yetersizliği, başarısız düzeltme demek değildir.";
    sinif = "uyari";
  }
  var acik = (kayit.unresolved_errors || []).map(kacis).join(", ") || "yok";
  var kareler = (kayit.new_observation_ids || []).map(kacis).join(", ") || "yok";
  document.getElementById("verify").innerHTML = "<p class=\"cagri " + sinif + "\">" + kacis(metin) + "</p><div class=\"meta\"><div><span>Sonuç</span><strong>" + kacis(degerYaz(sonuc)) + "</strong></div><div><span>Çözülmemiş kodlar</span><strong>" + acik + "</strong></div><div><span>Yeni gözlemler</span><strong>" + kareler + "</strong></div><div><span>Zaman</span><strong>" + kacis(zamanYaz(kayit.timestamp_ms)) + "</strong></div></div>";
}

function receteCiz() {
  var recete = durum.recete;
  if (!recete) {
    document.getElementById("recete").innerHTML = "<p class=\"bos\">Reçete yüklenmedi. Doğrulama durumu uydurulmadı.</p>";
    return;
  }
  var dogrulama = recete.verification || {};
  var durumYazi = dogrulama.status === "VERIFIED" ? "doğrulandı" : dogrulama.status === "UNVERIFIED" ? "doğrulanmadı" : "durum yok";
  var bayraklar = Object.keys(RECETE_BAYRAK).map(function (anahtar) {
    var deger = dogrulama[anahtar];
    var yazi = deger === true ? "doğrulandı" : deger === false ? "doğrulanmadı" : "kayıt yok";
    return "<li>" + kacis(RECETE_BAYRAK[anahtar]) + " · " + kacis(yazi) + "</li>";
  }).join("");
  var plan = recete.production_plan_allowed === true ? "açık" : recete.production_plan_allowed === false ? "kapalı" : "kayıt yok";
  document.getElementById("recete").innerHTML = "<div class=\"meta\"><div><span>Kimlik</span><strong>" + kacis(degerYaz(recete.recipe_id)) + "</strong></div><div><span>Rol</span><strong>" + kacis(recete.role === "production" ? "üretim adayı" : recete.role === "representative" ? "temsilî" : "rol yok") + "</strong></div><div><span>Doğrulama</span><strong>" + kacis(durumYazi) + "</strong></div><div><span>Üretim planı</span><strong>" + kacis(plan) + "</strong></div></div><ul class=\"liste\">" + bayraklar + "</ul>";
}

function baglantiCiz() {
  var goruntuYolu = alan(alan(durum.gozlem, "image"), "path");
  var satirlar = [
    ["Gözlem kaydı", durum.gozlem ? "yüklü" : "yok"],
    ["Karar kaydı", durum.karar ? "yüklü" : "yok"],
    ["Recovery kaydı", durum.recovery ? "yüklü" : "yok"],
    ["Doğrulama kaydı", durum.dogrulama ? "yüklü" : "yok"],
    ["Reçete", durum.recete ? "yüklü" : "yok"],
    ["Kamera dosyası", goruntuYolu ? "yol kayıtta var" : "yok"],
    ["O1 bağlantısı", "kayıt yok"]
  ];
  if (durum.baglanti === false) {
    satirlar.push(["Canlı bağlantı", "kesildi"]);
  } else if (durum.eski) {
    satirlar.push(["Canlı kayıt", "eski"]);
  } else if (durum.canliKaynak) {
    satirlar.push(["Canlı kayıt", "yerel dosya, çıkarım yok"]);
  }
  document.getElementById("baglanti").innerHTML = "<ul class=\"liste\">" + satirlar.map(function (satir) {
    return "<li>" + kacis(satir[0]) + " · " + kacis(satir[1]) + "</li>";
  }).join("") + "</ul>";
  var ozet = document.getElementById("baglanti-ozet");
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
  uyarilarCiz();
  oneriCiz();
  dagilimCiz(kodlar);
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
    kok.innerHTML = "<p class=\"bos\">Karar kaydı yok. Uyarı uydurulmadı.</p>";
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

function uyarilarCiz() {
  var kok = document.getElementById("uyarilar");
  var bulgular = (durum.karar && durum.karar.findings) || [];
  if (!durum.karar) {
    kok.innerHTML = "<p class=\"bos\">Karar kaydı yok. Uyarı uydurulmadı.</p>";
    return;
  }
  if (!bulgular.length) {
    kok.innerHTML = "<p class=\"bos\">Bu kararda bulgu yok.</p>";
    return;
  }
  kok.innerHTML = "<ul class=\"liste\">" + bulgular.map(function (bulgu) {
    return "<li><strong>" + kacis(degerYaz(bulgu.error_code)) + "</strong> " + kacis(degerYaz(bulgu.part_id)) + "<br>" + kacis(degerYaz(bulgu.explanation)) + "</li>";
  }).join("") + "</ul>";
}

function oneriCiz() {
  var kok = document.getElementById("oneri");
  var plan = durum.recovery;
  if (!plan) {
    kok.innerHTML = "";
    return;
  }
  var ilk = (plan.ordered_actions || [])[0];
  kok.innerHTML = ilk
    ? "<p class=\"bos\">İlk adım</p><p>" + kacis(eylemYaz(ilk.action)) + " · " + kacis(degerYaz(ilk.part_id || ilk.region_id)) + (ilk.description ? "<br>" + kacis(ilk.description) : "") + "</p>"
    : "<p class=\"bos\">Sıralı işlem yok.</p>";
}

function dagilimCiz(kodlar) {
  var kok = document.getElementById("dagilim");
  if (!durum.karar) {
    kok.innerHTML = "<p class=\"bos\">Hata dağılımı için karar kaydı yok.</p>";
    return;
  }
  if (!kodlar.length) {
    kok.innerHTML = "<p class=\"bos\">Bu kararda hata kodu yok.</p>";
    return;
  }
  var sayilar = {};
  ((durum.karar && durum.karar.findings) || []).forEach(function (bulgu) {
    if (!bulgu.error_code) {
      return;
    }
    sayilar[bulgu.error_code] = (sayilar[bulgu.error_code] || 0) + 1;
  });
  var enCok = 0;
  kodlar.forEach(function (kod) {
    enCok = Math.max(enCok, sayilar[kod] || 0);
  });
  kok.innerHTML = "<p class=\"bos\">Çubuk, bu karardaki bulgu sayısıdır. Ayrı kayıt sayısı yazılmaz.</p>" + kodlar.map(function (kod, sira) {
    var adet = sayilar[kod] || 0;
    var genislik = enCok ? (adet / enCok * 100) : 0;
    var sinif = sira === 1 ? " ikinci" : sira > 1 ? " ucuncu" : "";
    return "<div class=\"cubuk" + sinif + "\"><span>" + kacis(kod) + "</span><i><b style=\"width:" + genislik + "%\"></b></i><strong>" + adet + "</strong></div>";
  }).join("");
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
      ? "dolu"
      : parca.assembly_state === "PARTIAL"
        ? "kismi"
        : "eksik";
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

function benzersiz(liste) {
  return liste.filter(function (deger, sira) {
    return liste.indexOf(deger) === sira;
  });
}

function elleMod() {
  canliDurdur();
  durum.canliKaynak = false;
  durum.temsil = false;
  durum.uretim = false;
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
  document.getElementById("canli-izle").textContent = "Canlı kaydı durdur";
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
    dugme.textContent = "Canlı kaydı izle";
  }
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
  durum.canliKaynak = true;
  durum.temsil = paket.temsil === true;
  durum.uretim = false;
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
