#!/usr/bin/env python3
"""Türkçe Termux:API + Padros Termux 100M token sentetik ajan veri seti üreticisi.

- 60 araç (56 ajan/Termux:API + 6 Padros Termux ekosistem aracı)
- Eğitim: 100.000.000 token (train-00.jsonl .. train-09.jsonl)
- Doğrulama: 2.000.000 token (validation.jsonl)
- Test: 2.000.000 token (test.jsonl)
- Asya-Karar tokenizer.json ile aynı sayım yöntemi (tr-agent-100m uyumlu)
- Maskelenmiş kullanıcı istemiyle bölüm ayrımı (train/val/test sızıntısı 0)
"""
import collections, hashlib, json, os, random, re, sys, time
from pathlib import Path
from tokenizers import Tokenizer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arac_tanimlari import ARACLAR, ARAC_BY_NAME

TOK_YOL = "/home/padrosum/Projects/asya-karar/sonuc/karar-orta/tokenizer.json"
CIKIS = Path("/home/padrosum/Projects/tr-termux-api-100m")

# Zengin Türkçe varlık havuzları (bölümler arası sızıntısız çeşitlilik için)
ADLAR = ["Alihan", "Kerem", "Emre", "Yusuf", "Zeynep", "Elif", "Merve", "Can", "Burak", "Deniz",
         "Ahmet", "Mehmet", "Selin", "Ayşe", "Hakan", "Oğuz", "Tuna", "Ece", "Barış", "Kaan",
         "Mustafa", "Ceren", "Fatma", "Umut", "İrem", "Bora", "Defne", "Kuzey", "Sude", "Arda"]
SOYADLAR = ["Yılmaz", "Kaya", "Demir", "Çelik", "Şahin", "Öztürk", "Aydın", "Arslan", "Koç", "Kurt",
            "Özkan", "Aksoy", "Doğan", "Karakuş", "Polat", "Korkmaz", "Yıldız", "Aslan", "Uysal", "Eren"]
NUMARALAR = [f"05{p}{n:07d}" for p in (32, 33, 35, 42, 44, 51, 53, 54, 55) for n in range(1102345, 1102420, 7)]
DOSYALAR = ["notlar.txt", "rapor.pdf", "foto.jpg", "yedek.tar.gz", "ders.m4a", "ezgi.mp3", "belge.md",
            "manzara.jpg", "kilit.png", "liste.csv", "proje.zip", "kayit.opus", "fatura.pdf", "sunum.pptx",
            "saha_notu.txt", "harita.png", "arsiv.7z", "oturum.log", "ekran.jpg", "duyuru.txt"]
KLASORLER = ["~/storage/pictures", "~/storage/downloads", "~/storage/music", "~/notlar", "~/yedekler",
             "~/projeler", "~/belgeler", "~/sesler", "~/indirilenler", "~/saha"]
URLLER = ["https://padrosum.uk/blog", "https://ornek.org/kitap.pdf", "https://arsiv.net/rapor.pdf",
          "https://github.com/Padrosum/termux-padros", "https://belge.tr/kilavuz.pdf",
          "https://harita.org/veri.zip", "https://muzik.net/parca.mp3", "https://site.tr/duvar.jpg",
          "https://kaynak.edu/makale.pdf", "https://duyuru.org/not.txt"]
AGLAR = ["EvWiFi-5G", "PadrosNet", "KafeMisafir", "Kutuphane-Edu", "YurtNet", "Ofis-5GHz", "FiberEv", "MobilSpot"]
PAKETLER = ["hilal", "mehtap", "izci", "psifre", "ajan", "paylas", "pdolar", "neovim", "ripgrep", "jq", "tmux", "git", "tor"]
METINLER = [
    "Yedekleme başarıyla tamamlandı", "Toplantı 15 dakika sonra başlıyor", "Derleme hatasız bitti",
    "Yoldayım on dakikaya geliyorum", "Şarj doldu prizden çekebilirsin", "Kargo teslim alındı",
    "Akşam parkta buluşalım mı", "Sunucu yeniden başlatıldı", "Not dosyası güncellendi",
    "Sınav saati öne alınmış", "Kütüphanedeyim birazdan çıkacağım", "Dosya aktarımı bitti",
    "Yeni sürüm hazır", "İnternet bağlantısı geri geldi", "Alarm kapatıldı", "Kahve hazır",
]
BASLIKLAR = ["Yedek", "Uyarı", "Hatırlatma", "Durum", "Derleme", "Görev", "Bilgi", "Fener", "Kayıt", "Sistem", "Ağ", "Not"]
KIMLIKLER = ["yedek1", "fener", "derleme", "hatirlat", "pil_uyari", "ag_kontrol", "notlar", "gorev01", "muzik", "indir"]
KANALLAR = [("yedek", "Yedekler"), ("uyari", "Uyarilar"), ("sistem", "Sistem"), ("gorev", "Gorevler"), ("ag", "AgBildirim")]
SAF_URILER = [
    "content://com.android.externalstorage.documents/tree/primary%3ADocuments",
    "content://com.android.externalstorage.documents/tree/primary%3ADownload",
    "content://com.android.externalstorage.documents/tree/primary%3ANotlar",
    "content://com.android.externalstorage.documents/tree/9016-4EF8%3AYedekler",
    "content://com.android.externalstorage.documents/document/primary%3ADocuments%2Fnot.txt",
    "content://com.android.externalstorage.documents/document/primary%3ANotlar%2Fgunluk.md",
]
BETIKLER = ["~/yedek.sh", "~/bin/kontrol.sh", "~/bin/senkron.sh", "~/scripts/temizle.sh", "~/bin/pil_izle.sh"]
ANAHTARLAR = ["imzam", "kasa_anahtar", "yedek_key", "oturum_ec", "padros_rsa", "not_imza"]
SENSORLER = ["light", "accelerometer", "gyroscope", "proximity", "magnetic", "pressure", "step_counter"]
SOZ_SONU = ["", " lütfen", " hocam", " hemen", " bir bak", " bakalım", " misin?", " edebilir misin?", " yapar mısın?"]


def _ornek_uret(arac_ad, rnd):
    """Tek bir araç için (kullanici_istemi, argumanlar, arac_sonucu, asistan_ozeti) döndürür."""
    kisi = f"{rnd.choice(ADLAR)} {rnd.choice(SOYADLAR)}"
    num = rnd.choice(NUMARALAR)
    dosya = rnd.choice(DOSYALAR)
    klasor = rnd.choice(KLASORLER)
    url = rnd.choice(URLLER)
    metin = rnd.choice(METINLER)
    baslik = rnd.choice(BASLIKLAR)
    kimlik = rnd.choice(KIMLIKLER)
    son = rnd.choice(SOZ_SONU)

    if arac_ad == "pil_durumu":
        q = rnd.choice([
            "Telefonun pili yüzde kaç kaldı", "Batarya durumu ve sıcaklığı nedir",
            "Şarj oluyor mu pil bilgisine bak", "Pil sağlık durumunu ve akımını göster",
            "Şu an şarjım kaç", "Batarya yüzdesini ve sıcaklığını kontrol et",
        ]) + son
        yuzde = rnd.randint(5, 100)
        st = rnd.choice(["CHARGING", "DISCHARGING", "FULL", "NOT_CHARGING"])
        res = {"percentage": yuzde, "status": st, "plugged": "PLUGGED_USB" if st == "CHARGING" else "UNPLUGGED", "health": "GOOD", "temperature": round(rnd.uniform(24.0, 41.5), 1)}
        return q, {}, res, f"Pil %{yuzde} ({st}), sıcaklık {res['temperature']}°C, sağlık GOOD."

    if arac_ad == "parlaklik":
        if rnd.random() < 0.35:
            q = rnd.choice(["Ekran parlaklığını otomatik moda al", "Parlaklığı telefona bırak otomatik olsun", "Otomatik ekran parlaklığını aç"]) + son
            return q, {"otomatik": True}, {"ok": True, "mode": "auto"}, "Ekran parlaklığı otomatik moda ayarlandı."
        v = rnd.choice([15, 30, 45, 60, 80, 100, 120, 150, 180, 200, 220, 255])
        q = rnd.choice([f"Ekran parlaklığını {v} yap", f"Parlaklığı {v} seviyesine getir", f"Ekran ışığını {v} olarak ayarla", f"Parlaklık değerini {v} yap"]) + son
        return q, {"deger": v}, {"ok": True, "brightness": v}, f"Ekran parlaklığı {v}/255 olarak ayarlandı."

    if arac_ad == "fener":
        d = rnd.choice(["ac", "kapat"])
        q = rnd.choice(["Feneri aç", "Telefonun ışığını yak", "El fenerini yak"] if d == "ac" else ["Feneri kapat", "Telefon ışığını söndür", "El fenerini söndür"]) + son
        return q, {"durum": d}, {"ok": True, "torch": d == "ac"}, f"Fener {'açıldı' if d == 'ac' else 'kapatıldı'}."

    if arac_ad == "titret":
        ms = rnd.choice([200, 300, 500, 800, 1000, 1500, 2000])
        zorla = rnd.random() < 0.4
        args = {"sure_ms": ms}
        if zorla:
            args["zorla"] = True
            q = rnd.choice([f"Telefonu sessizde olsa bile {ms} milisaniye titret", f"Zorla {ms} ms titreşim ver"]) + son
        else:
            q = rnd.choice([f"Telefonu {ms} ms titret", f"{ms} milisaniye titreşim gönder", f"Bana {ms} ms titreşimle uyarı ver"]) + son
        return q, args, {"ok": True, "duration_ms": ms, "force": zorla}, f"Telefon {ms} ms titretildi."

    if arac_ad == "ses_ayarla":
        if rnd.random() < 0.3:
            q = rnd.choice(["Tüm ses düzeylerini göster", "Telefonun ses seviyelerine bak", "Kanalların ses düzeyi kaçta"]) + son
            res = [{"stream": "music", "volume": 8, "max_volume": 15}, {"stream": "ring", "volume": 5, "max_volume": 7}, {"stream": "alarm", "volume": 6, "max_volume": 7}]
            return q, {}, res, "Müzik 8/15, zil 5/7, alarm 6/7 düzeyinde."
        kn = rnd.choice(["muzik", "zil", "bildirim", "alarm", "sistem", "arama"])
        kn_tr = {"muzik": "müzik", "zil": "zil", "bildirim": "bildirim", "alarm": "alarm", "sistem": "sistem", "arama": "arama"}[kn]
        dz = rnd.randint(0, 15)
        q = rnd.choice([f"{kn_tr.capitalize()} sesini {dz} yap", f"{kn_tr} ses düzeyini {dz} olarak ayarla", f"Telefonun {kn_tr} sesini {dz} seviyesine çek"]) + son
        return q, {"kanal": kn, "duzey": dz}, {"ok": True, "stream": kn, "volume": dz}, f"{kn_tr.capitalize()} sesi {dz} düzeyine ayarlandı."

    if arac_ad == "ses_bilgi":
        q = rnd.choice(["Bluetooth kulaklık bağlı mı ses bilgisine bak", "Ses donanımı bilgilerini göster", "Kablolu kulaklık takılı mı kontrol et"]) + son
        bt = rnd.choice([True, False])
        res = {"PROPERTY_OUTPUT_SAMPLE_RATE": "48000", "BLUETOOTH_A2DP_IS_ON": bt, "WIREDHEADSET_IS_CONNECTED": not bt}
        return q, {}, res, f"Örnekleme 48000 Hz, Bluetooth A2DP: {'açık' if bt else 'kapalı'}."

    if arac_ad == "sensor_oku":
        isl = rnd.choice(["liste", "oku", "temizle"])
        if isl == "liste":
            q = rnd.choice(["Telefondaki tüm sensörleri listele", "Hangi algılayıcılar var göster"]) + son
            return q, {"islem": "liste"}, {"sensors": SENSORLER}, f"Toplam {len(SENSORLER)} sensör bulundu."
        if isl == "temizle":
            q = rnd.choice(["Açık kalan sensörleri kapat temizle", "Tüm sensör dinlemelerini sonlandır"]) + son
            return q, {"islem": "temizle"}, {"ok": True}, "Açık sensörler serbest bırakıldı."
        s = rnd.choice(SENSORLER)
        n = rnd.choice([1, 2, 3, 5])
        q = rnd.choice([f"{s} sensöründen {n} ölçüm al", f"{s} algılayıcısını {n} kez oku"]) + son
        return q, {"islem": "oku", "ad": s, "sayi": n}, {s: {"values": [round(rnd.uniform(0, 500), 2)]}}, f"{s} sensöründen {n} ölçüm alındı."

    if arac_ad == "duvarkagidi":
        kilit = rnd.random() < 0.45
        yer = "kilit ekranı " if kilit else ""
        if rnd.random() < 0.65:
            q = rnd.choice([f"{dosya} resmini {yer}duvar kâğıdı yap", f"{yer.capitalize()}duvar kâğıdını {dosya} dosyasıyla değiştir"]) + son
            args = {"dosya": dosya, **({"kilit": True} if kilit else {})}
        else:
            q = rnd.choice([f"{url} adresindeki resmi {yer}duvar kâğıdı yap"]) + son
            args = {"adres": url, **({"kilit": True} if kilit else {})}
        return q, args, {"ok": True}, f"{yer.capitalize() or 'Ana ekran '}duvar kâğıdı güncellendi."

    if arac_ad == "parmakizi":
        if rnd.random() < 0.5:
            q = rnd.choice([f"'{baslik}' başlığıyla parmak izi doğrulaması iste", f"Parmak izi penceresini {baslik} başlığıyla aç"]) + son
            args = {"baslik": baslik}
        else:
            q = rnd.choice(["Parmak iziyle kimliğimi doğrula", "Parmak izi taramasını başlat"]) + son
            args = {}
        return q, args, {"auth_result": "AUTH_RESULT_SUCCESS", "failed_attempts": 0, "errors": []}, "Parmak izi başarıyla doğrulandı."

    if arac_ad == "kizilotesi":
        if rnd.random() < 0.4:
            q = rnd.choice(["Kızılötesi vericinin desteklediği frekansları göster", "IR frekans aralığına bak"]) + son
            return q, {"islem": "bilgi"}, [{"min": 30000, "max": 60000}], "Desteklenen IR frekans aralığı 30000–60000 Hz."
        hz = rnd.choice([36000, 38000, 40000])
        des = rnd.choice(["9000,4500,560,560", "4500,4500,560,1690", "2400,600,1200,600"])
        q = rnd.choice([f"{hz} Hz frekansıyla {des} kızılötesi sinyali gönder", f"Kumandadan {hz} Hz ile {des} desenini yolla"]) + son
        return q, {"islem": "gonder", "frekans": hz, "desen": des}, {"ok": True}, f"{hz} Hz kızılötesi sinyal gönderildi."

    if arac_ad == "nfc_islem":
        isl = rnd.choice(["oku_kisa", "oku_tam", "yaz"])
        if isl == "yaz":
            q = rnd.choice([f"NFC etiketine '{metin}' yaz", f"NFC kartına {metin} metnini kaydet"]) + son
            return q, {"islem": "yaz", "metin": metin}, {"ok": True}, "Metin NFC etiketine yazıldı."
        q = rnd.choice(["NFC etiketini tam olarak oku", "NFC kartının bütün verisini oku"] if isl == "oku_tam" else ["NFC etiketini kısa biçimde oku", "NFC kartını hızlıca oku"]) + son
        return q, {"islem": isl}, {"id": "04A1B2C3", "text": metin}, f"NFC etiketi okundu: {metin}"

    if arac_ad == "usb_aygit":
        if rnd.random() < 0.6:
            q = rnd.choice(["Takılı USB aygıtlarını listele", "Telefona bağlı USB cihazları göster"]) + son
            return q, {"islem": "liste"}, ["/dev/bus/usb/001/002"], "1 USB aygıtı bulundu: /dev/bus/usb/001/002."
        dev = "/dev/bus/usb/001/002"
        q = rnd.choice([f"{dev} USB aygıtı için erişim izni iste", f"{dev} cihazına USB izni aç"]) + son
        return q, {"islem": "izin", "aygit": dev}, {"ok": True, "granted": True}, f"{dev} için USB izni verildi."

    if arac_ad == "balon":
        args = {"metin": metin}
        ek = ""
        if rnd.random() < 0.45:
            kon = rnd.choice(["ust", "orta", "alt"])
            args["konum"] = kon
            ek = f" ekranın {kon} kısmında"
        if rnd.random() < 0.3:
            args["kisa"] = True
            ek += " kısa süre"
        q = rnd.choice([f"Ekranda{ek} '{metin}' diye balon mesajı göster", f"Toast olarak{ek} '{metin}' çıkar"]) + son
        return q, args, {"ok": True}, f"Balon mesajı gösterildi: {metin}"

    if arac_ad == "bildirim_gonder":
        args = {"baslik": baslik, "icerik": metin}
        ek = ""
        if rnd.random() < 0.4:
            args["kimlik"] = kimlik
            ek += f" ({kimlik} kimliğiyle)"
        if rnd.random() < 0.35:
            args["ses"] = True
            ek += " sesli"
        q = rnd.choice([f"'{baslik}' başlığı ve '{metin}' içeriğiyle{ek} bildirim gönder", f"{baslik} başlıklı{ek} bildirim at: {metin}"]) + son
        return q, args, {"ok": True, "id": args.get("kimlik", "default")}, f"'{baslik}' bildirimi gönderildi."

    if arac_ad == "bildirimler":
        q = rnd.choice(["Ekrandaki bütün bildirimleri listele", "Şu an hangi bildirimler var göster", "Aktif bildirimlere bak"]) + son
        res = [{"packageName": "com.termux", "title": baslik, "content": metin, "when": "16:40"}]
        return q, {}, res, f"1 aktif bildirim var: {baslik} — {metin}."

    if arac_ad == "bildirim_sil":
        q = rnd.choice([f"{kimlik} kimlikli bildirimi kaldır", f"{kimlik} bildirimini sil"]) + son
        return q, {"kimlik": kimlik}, {"ok": True}, f"{kimlik} bildirimi kaldırıldı."

    if arac_ad == "bildirim_kanali":
        cid, cad = rnd.choice(KANALLAR)
        if rnd.random() < 0.65:
            q = rnd.choice([f"{cid} kimliği ve {cad} adıyla bildirim kanalı aç", f"Yeni bildirim kanalı oluştur: kimlik {cid}, ad {cad}"]) + son
            return q, {"islem": "ac", "kimlik": cid, "ad": cad}, {"ok": True}, f"{cad} ({cid}) bildirim kanalı açıldı."
        q = rnd.choice([f"{cid} bildirim kanalını sil", f"{cid} kanalını kaldır"]) + son
        return q, {"islem": "sil", "kimlik": cid}, {"ok": True}, f"{cid} bildirim kanalı silindi."

    if arac_ad == "diyalog_sor":
        tur = rnd.choice(["metin", "onay", "tek", "tarih", "saat", "konusma"])
        args = {"tur": tur, "baslik": baslik}
        if tur == "tek":
            sec = rnd.choice(["Mor,Mavi,Yeşil", "Düşük,Orta,Yüksek", "Hızlı,Normal,Sessiz"])
            args["secenekler"] = sec
            q = rnd.choice([f"'{baslik}' başlığıyla '{sec}' seçeneklerinden tek seçim penceresi aç"]) + son
            return q, args, {"code": 0, "index": 0, "text": sec.split(",")[0]}, f"Kullanıcı '{sec.split(',')[0]}' seçti."
        if tur == "onay":
            q = rnd.choice([f"'{baslik}' başlığıyla evet-hayır onay penceresi sor"]) + son
            return q, args, {"code": 0, "text": "yes"}, "Kullanıcı onay verdi (yes)."
        if tur == "konusma":
            q = rnd.choice([f"'{baslik}' başlığıyla Türkçe konuşma girişi penceresi aç", f"Sesle metin almak için '{baslik}' konuşma diyaloğunu aç"]) + son
            return q, args, {"code": 0, "text": metin}, f"Konuşma metni alındı: {metin}"
        q = rnd.choice([f"'{baslik}' başlığıyla {tur} giriş penceresi aç"]) + son
        return q, args, {"code": 0, "text": "2026-12-31" if tur == "tarih" else "17:30" if tur == "saat" else metin}, f"{tur} diyaloğundan yanıt alındı."

    if arac_ad == "pano_oku":
        q = rnd.choice(["Panodaki metni oku", "Son kopyaladığım yazıyı göster", "Pano içeriğini getir"]) + son
        return q, {}, {"text": metin}, f"Panodaki metin: {metin}"

    if arac_ad == "panoya_kopyala":
        q = rnd.choice([f"'{metin}' yazısını panoya kopyala", f"Panoya '{metin}' koy"]) + son
        return q, {"metin": metin}, {"ok": True}, "Metin panoya kopyalandı."

    if arac_ad == "dosya_paylas":
        isl = rnd.choice(["ac", "gonder", "duzenle"])
        q = rnd.choice([f"{dosya} dosyasını başka uygulamaya gönder" if isl == "gonder" else f"{dosya} dosyasını uygun uygulamayla aç" if isl == "ac" else f"{dosya} dosyasını düzenleme uygulamasıyla aç"]) + son
        return q, {"dosya": dosya, "islem": isl}, {"ok": True}, f"{dosya} için paylaşım ({isl}) başlatıldı."

    if arac_ad == "dosya_indir":
        args = {"adres": url}
        if rnd.random() < 0.5:
            args["baslik"] = baslik
            q = rnd.choice([f"{url} dosyasını '{baslik}' başlığıyla indir"]) + son
        else:
            q = rnd.choice([f"{url} adresindeki dosyayı indirme yöneticisiyle indir", f"{url} bağlantısını indir"]) + son
        return q, args, {"ok": True, "url": url}, f"{url} indirme kuyruğuna eklendi."

    if arac_ad == "dosya_sec":
        q = rnd.choice([f"Dosya seçiciyi açıp seçtiğim dosyayı {dosya} olarak kaydet", f"Telefondan dosya seçip {dosya} adıyla Termux'a al"]) + son
        return q, {"hedef": dosya}, {"ok": True, "target": dosya}, f"Dosya seçici açıldı, hedef: {dosya}."

    if arac_ad == "medya_tara":
        alt = rnd.random() < 0.5
        q = rnd.choice([f"{klasor} klasörünü alt klasörleriyle birlikte galeriye tanıt" if alt else f"{klasor} yolundaki dosyaları medya taramasından geçir"]) + son
        args = {"yol": klasor, **({"alt": True} if alt else {})}
        return q, args, {"ok": True, "scanned": rnd.randint(3, 45)}, f"{klasor} galeriye tanıtıldı."

    if arac_ad == "muzik_calar":
        km = rnd.choice(["cal", "duraklat", "dur", "bilgi"])
        if km == "cal":
            sesd = rnd.choice(["ezgi.mp3", "anadolu_rock.flac", "ders_kaydi.m4a", "muzik.ogg"])
            q = rnd.choice([f"{sesd} ses dosyasını çal", f"{sesd} parçasını oynat"]) + son
            return q, {"komut": "cal", "dosya": sesd}, {"ok": True, "playing": sesd}, f"{sesd} çalınıyor."
        soz = {"duraklat": "Müziği duraklat", "dur": "Müzik çaları tamamen durdur", "bilgi": "Şu an hangi şarkı çalıyor bilgisini göster"}[km]
        return soz + son, {"komut": km}, {"ok": True, "state": km}, f"Müzik çalar işlemi ({km}) tamamlandı."

    if arac_ad == "ses_kayit":
        isl = rnd.choice(["baslat", "bilgi", "bitir"])
        if isl == "baslat":
            sd = rnd.choice(["ders.m4a", "toplanti.opus", "not.m4a", "ses_kaydi.aac"])
            sn = rnd.choice([30, 60, 120, 300, 0])
            args = {"islem": "baslat", "dosya": sd, "sure_sn": sn}
            q = rnd.choice([f"Mikrofondan {sd} dosyasına {sn} saniyelik ses kaydı başlat" if sn else f"Mikrofondan {sd} dosyasına sınırsız ses kaydı başlat"]) + son
            return q, args, {"ok": True, "recording": True, "file": sd}, f"{sd} için ses kaydı başladı."
        q = ("Süren ses kaydını durdur bitir" if isl == "bitir" else "Aktif ses kaydı bilgisini göster") + son
        return q, {"islem": isl}, {"isRecording": isl == "bilgi"}, f"Ses kaydı ({isl}) işlendi."

    if arac_ad == "sesli_oku":
        args = {"metin": metin}
        if rnd.random() < 0.45:
            args["dil"] = "turkce"
        if rnd.random() < 0.35:
            args["kanal"] = rnd.choice(["muzik", "bildirim"])
        q = rnd.choice([f"'{metin}' cümlesini sesli oku", f"Hoparlörden '{metin}' diye seslendir"]) + son
        return q, args, {"ok": True}, "Metin sesli okundu."

    if arac_ad == "ses_motorlari":
        q = rnd.choice(["Yüklü konuşma TTS motorlarını listele", "Telefondaki ses motorları hangileri"]) + son
        return q, {}, [{"name": "com.google.android.tts", "default": True}], "Varsayılan konuşma motoru: com.google.android.tts."

    if arac_ad == "dinle":
        anl = rnd.random() < 0.4
        q = ("İngilizce konuşmayı anlık yazıya çevir" if anl else "Mikrofondan İngilizce konuşmayı dinleyip yazıya dök") + son
        return q, ({"anlik": True} if anl else {}), {"text": "battery status check"}, "Konuşma yazıya çevrildi."

    if arac_ad == "foto_cek":
        fn = rnd.choice(["foto.jpg", "selfie.jpg", "belge.jpg", "kazi_alan.jpg", "not_foto.jpg"])
        cam = rnd.choice([0, 1])
        yer = "ön kamerayla" if cam == 1 else "arka kamerayla"
        q = rnd.choice([f"{yer.capitalize()} fotoğraf çekip {fn} olarak kaydet", f"{cam} numaralı kamerayla {fn} fotoğrafı çek"]) + son
        return q, {"dosya": fn, "kamera": cam}, {"ok": True, "file": fn, "camera": cam}, f"Fotoğraf {fn} olarak kaydedildi."

    if arac_ad == "kamera_bilgi":
        q = rnd.choice(["Kameraların bilgisini ve numaralarını göster", "Hangi kameralar var listele"]) + son
        return q, {}, [{"id": "0", "facing": "back"}, {"id": "1", "facing": "front"}], "0: arka kamera, 1: ön kamera."

    if arac_ad == "telefon_ara":
        q = rnd.choice([f"{num} numarasını ara", f"{num} numarasına telefon aç"]) + son
        return q, {"numara": num}, {"ok": True, "dialing": num}, f"{num} aranıyor."

    if arac_ad == "arama_gecmisi":
        n = rnd.choice([5, 10, 15, 20])
        q = rnd.choice([f"Son {n} arama geçmişini listele", f"Cevapsız ve gelen son {n} aramayı göster"]) + son
        return q, {"sayi": n}, [{"name": kisi, "phone_number": num, "type": "MISSED", "duration": 0}], f"Son {n} arama listelendi; en son cevapsız: {kisi}."

    if arac_ad == "rehber_listele":
        q = rnd.choice(["Rehberdeki kişileri listele", "Kişiler listesini getir"]) + son
        return q, {}, [{"name": kisi, "number": num}], f"Rehber listelendi ({kisi}: {num})."

    if arac_ad == "sms_listele":
        n = rnd.choice([1, 5, 10, 20])
        tur = rnd.choice(["hepsi", "gelen", "giden"])
        args = {"sayi": n, "tur": tur}
        q = rnd.choice([f"Son {n} {tur} SMS mesajını göster", f"Telefonumdaki son {n} {tur} mesajı listele"]) + son
        return q, args, [{"sender": kisi, "number": num, "body": metin, "read": True}], f"Son {n} {tur} SMS listelendi."

    if arac_ad == "sms_gonder":
        q = rnd.choice([f"{num} numarasına '{metin}' diye SMS gönder", f"{num} alıcısına '{metin}' mesajı at"]) + son
        return q, {"kime": num, "metin": metin}, {"ok": True, "to": num}, f"{num} numarasına SMS gönderildi."

    if arac_ad == "hat_bilgi":
        q = rnd.choice(["SIM kart ve operatör bilgisini göster", "Hangi mobil ağa bağlıyım hat bilgisine bak"]) + son
        return q, {}, {"network_operator_name": "Vodafone TR", "network_type": "LTE", "sim_state": "READY"}, "Operatör Vodafone TR, ağ LTE."

    if arac_ad == "hucre_bilgi":
        q = rnd.choice(["Çevredeki baz istasyonlarını ve sinyal gücünü göster", "Hücre sinyali kaç dBm bak"]) + son
        return q, {}, [{"type": "lte", "registered": True, "dbm": -88}], "Bağlı LTE baz istasyonu: -88 dBm."

    if arac_ad == "wifi_bilgi":
        ag = rnd.choice(AGLAR)
        q = rnd.choice(["Bağlı olduğum Wi-Fi ağının adını ve IP adresini göster", "Wi-Fi bağlantı bilgisine bak", "Telefonun yerel IP adresi ne"]) + son
        res = {"ssid": ag, "ip": f"192.168.1.{rnd.randint(10, 220)}", "rssi": rnd.randint(-75, -40), "link_speed_mbps": rnd.choice([144, 433, 866]), "frequency_mhz": 5180}
        return q, {}, res, f"Wi-Fi: {ag}, IP: {res['ip']}, hız: {res['link_speed_mbps']} Mbps."

    if arac_ad == "wifi_tara":
        q = rnd.choice(["Çevredeki Wi-Fi ağlarını tara listele", "Yakındaki kablosuz ağları göster"]) + son
        return q, {}, [{"ssid": a, "rssi": -55 - i*6} for i, a in enumerate(rnd.sample(AGLAR, 3))], "Çevrede 3 Wi-Fi ağı bulundu."

    if arac_ad == "wifi_guc":
        d = rnd.choice(["ac", "kapat"])
        q = ("Wi-Fi bağlantısını aç" if d == "ac" else "Wi-Fi'ı kapat") + son
        return q, {"durum": d}, {"ok": True, "enabled": d == "ac"}, f"Wi-Fi {'açıldı' if d == 'ac' else 'kapatıldı'}."

    if arac_ad == "konum_al":
        kyn = rnd.choice(["gps", "ag", "pasif"])
        ist = rnd.choice(["bir", "son"])
        args = {"kaynak": kyn, "istek": ist}
        k_tr = {"gps": "GPS", "ag": "ağ", "pasif": "pasif"}[kyn]
        q = rnd.choice([f"{k_tr} kaynağından {'son bilinen' if ist == 'son' else 'güncel'} konumumu al", f"Neredeyim {k_tr} ile konum bilgisine bak"]) + son
        res = {"latitude": round(rnd.uniform(36.8, 41.2), 5), "longitude": round(rnd.uniform(27.0, 41.0), 5), "accuracy": rnd.randint(5, 35)}
        return q, args, res, f"Konum: {res['latitude']}, {res['longitude']} (±{res['accuracy']} m)."

    if arac_ad == "klasor_izni":
        q = rnd.choice(["Yeni bir Android SAF klasörüne erişim izni al", "Klasör seçtirip SAF izni ekle"]) + son
        return q, {}, {"uri": SAF_URILER[0]}, f"Klasör izni alındı: {SAF_URILER[0]}"

    if arac_ad == "klasorler":
        q = rnd.choice(["İzin verilmiş SAF klasörlerini listele", "Hangi Android klasörlerine erişimim var"]) + son
        return q, {}, [{"name": "Documents", "uri": SAF_URILER[0]}], "1 izinli SAF klasörü var: Documents."

    if arac_ad == "klasor_listele":
        u = rnd.choice(SAF_URILER[:4])
        q = rnd.choice([f"{u} SAF klasörünün içindekileri listele"]) + son
        return q, {"uri": u}, [{"name": dosya, "length": 4096}], f"Klasör listelendi ({dosya})."

    if arac_ad == "klasor_olustur":
        u = rnd.choice(SAF_URILER[:4])
        ad = rnd.choice(["Arsiv", "Yedek2026", "Dersler", "Notlar", "Raporlar"])
        q = rnd.choice([f"{u} klasörü içinde {ad} adında yeni klasör oluştur"]) + son
        return q, {"uri": u, "ad": ad}, {"ok": True, "name": ad}, f"{ad} klasörü oluşturuldu."

    if arac_ad == "belge_olustur":
        u = rnd.choice(SAF_URILER[:4])
        q = rnd.choice([f"{u} klasöründe text/plain türünde {dosya} belgesi oluştur"]) + son
        return q, {"uri": u, "ad": dosya, "tur": "text/plain"}, {"uri": SAF_URILER[4]}, f"{dosya} belgesi oluşturuldu."

    if arac_ad == "belge_oku":
        u = rnd.choice(SAF_URILER[4:])
        q = rnd.choice([f"{u} belgesinin içeriğini oku"]) + son
        return q, {"uri": u}, {"content": metin}, f"Belge içeriği: {metin}"

    if arac_ad == "belge_yaz":
        u = rnd.choice(SAF_URILER[4:])
        q = rnd.choice([f"{u} belgesine '{metin}' metnini yaz"]) + son
        return q, {"uri": u, "icerik": metin}, {"ok": True}, "Belgeye yazıldı."

    if arac_ad == "belge_bilgi":
        u = rnd.choice(SAF_URILER[4:])
        q = rnd.choice([f"{u} dosyasının boyut ve tür bilgisini getir"]) + son
        return q, {"uri": u}, {"name": "not.txt", "type": "text/plain", "length": 1240}, "Belge: not.txt (text/plain, 1240 bayt)."

    if arac_ad == "belge_sil":
        u = rnd.choice(SAF_URILER[4:])
        q = rnd.choice([f"{u} belgesini sil"]) + son
        return q, {"uri": u}, {"ok": True}, "Belge silindi."

    if arac_ad == "gorev_zamanla":
        isl = rnd.choice(["ekle", "bekleyenler", "iptal", "hepsini_iptal"])
        if isl == "ekle":
            bt = rnd.choice(BETIKLER)
            no = rnd.randint(1, 20)
            ms = rnd.choice([900000, 1800000, 3600000, 7200000])
            q = rnd.choice([f"{bt} betiğini {no} numarayla {ms} ms aralıkla şarjdayken çalışacak şekilde zamanla"]) + son
            return q, {"islem": "ekle", "betik": bt, "no": no, "aralik_ms": ms, "sarjda": True}, {"ok": True, "job_id": no}, f"Görev #{no} ({bt}) zamanlandı."
        if isl == "iptal":
            no = rnd.randint(1, 20)
            q = rnd.choice([f"{no} numaralı zamanlı görevi iptal et"]) + son
            return q, {"islem": "iptal", "no": no}, {"ok": True}, f"Görev #{no} iptal edildi."
        q = ("Bekleyen zamanlı görevleri listele" if isl == "bekleyenler" else "Bütün zamanlı görevleri iptal et") + son
        return q, {"islem": isl}, {"ok": True, "jobs": []}, f"Zamanlı görev işlemi ({isl}) tamamlandı."

    if arac_ad == "anahtar_deposu":
        isl = rnd.choice(["listele", "uret", "sil"])
        if isl == "listele":
            q = rnd.choice(["Android keystore içindeki anahtarları listele"]) + son
            return q, {"islem": "listele"}, [{"alias": "imzam", "algorithm": "EC"}], "1 anahtar bulundu: imzam (EC)."
        ak = rnd.choice(ANAHTARLAR)
        if isl == "uret":
            t = rnd.choice(["ec", "rsa"])
            q = rnd.choice([f"Android anahtar deposunda {ak} adında {t.upper()} anahtarı üret"]) + son
            return q, {"islem": "uret", "ad": ak, "tur": t}, {"ok": True, "alias": ak}, f"{ak} ({t.upper()}) anahtarı üretildi."
        q = rnd.choice([f"{ak} anahtarını keystore deposundan sil"]) + son
        return q, {"islem": "sil", "ad": ak}, {"ok": True}, f"{ak} anahtarı silindi."

    if arac_ad == "api_servis":
        d = rnd.choice(["ac", "kapat"])
        q = ("Termux:API arka plan servisini başlat" if d == "ac" else "Termux:API arka plan servisini durdur") + son
        return q, {"durum": d}, {"ok": True}, f"Termux:API servisi {'başlatıldı' if d == 'ac' else 'durduruldu'}."

    if arac_ad == "paket_yonet":
        isl = rnd.choice(["kur", "kaldir", "ara", "guncelle"])
        if isl == "guncelle":
            q = rnd.choice(["ae ile tüm paketleri güncelle", "Padros Termux paketlerini yükselt"]) + son
            return q, {"islem": "guncelle"}, {"ok": True, "updated": 3}, "Tüm ae paketleri güncellendi."
        pk = rnd.choice(PAKETLER)
        soz = {"kur": f"ae ile {pk} paketini kur", "kaldir": f"ae ile {pk} paketini kaldır", "ara": f"ae deposunda {pk} paketini ara"}[isl]
        return soz + son, {"islem": isl, "paket": pk}, {"ok": True, "package": pk}, f"ae {isl} ({pk}) tamamlandı."

    if arac_ad == "padros_yedek":
        isl = rnd.choice(["gonder", "al", "durum"])
        soz = {"gonder": "Termux ortamını şifreli olarak GitHub yedeğine gönder", "al": "Şifreli Termux yedeğini GitHub'dan geri al", "durum": "Padros yedek durumunu kontrol et"}[isl]
        return soz + son, {"islem": isl}, {"ok": True, "repo": "termux-yedek"}, f"Padros yedek ({isl}) tamamlandı."

    if arac_ad == "padros_durum":
        isl = rnd.choice(["durum", "guncelle", "masaustu_ac", "masaustu_kapat"])
        soz = {
            "durum": "termux-padros sistem durumunu ve eksik paketleri kontrol et",
            "guncelle": "termux-padros ortamını son sürüme güncelle",
            "masaustu_ac": "Padros tmux masaüstünü aç",
            "masaustu_kapat": "Padros tmux masaüstünü kapat",
        }[isl]
        return soz + son, {"islem": isl}, {"ok": True}, f"termux-padros ({isl}) tamamlandı."

    if arac_ad == "hilal_tarayici":
        torsuz = rnd.random() < 0.3
        q = (f"{url} adresini Hilal tarayıcısında Tor olmadan aç" if torsuz else f"{url} sayfasını Hilal ile Tor üzerinden aç") + son
        args = {"adres": url, **({"torsuz": True} if torsuz else {})}
        return q, args, {"ok": True, "tor": not torsuz}, f"{url} Hilal ile açıldı."

    if arac_ad == "izci_sorgula":
        t = rnd.choice(["kullanici", "alan", "ip"])
        hd = rnd.choice(["padrosum", "alihan63", "testuser"] if t == "kullanici" else ["padrosum.uk", "ornek.org", "github.com"] if t == "alan" else ["1.1.1.1", "8.8.8.8", "9.9.9.9"])
        q = rnd.choice([f"izci ile {hd} için {t} OSINT sorgusu yap", f"{hd} ({t}) bilgisini izci ile araştır"]) + son
        return q, {"tur": t, "hedef": hd}, {"ok": True, "target": hd, "matches": 4}, f"izci {t} sorgusu tamamlandı ({hd})."

    if arac_ad == "yerel_paylas":
        q = rnd.choice([f"{dosya} dosyasını yerel ağda QR kodla paylaş", f"{dosya} için paylas ile geçici indirme bağlantısı aç"]) + son
        return q, {"dosya": dosya}, {"ok": True, "url": "http://192.168.1.42:8791/a9f3", "expires_min": 30}, f"{dosya} 30 dakikalığına yerel ağda paylaşıldı."

    raise ValueError(arac_ad)


def diyalog_uret(rnd, idx):
    """Tek veya 2-3 adımlı doğal Türkçe Termux:API diyaloğu üretir."""
    zincir = rnd.random() < 0.55
    if not zincir:
        a = rnd.choice(ARACLAR)
        q, args, res, ozet = _ornek_uret(a["name"], rnd)
        msgs = [
            {"role": "user", "content": q},
            {"role": "assistant", "content": json.dumps({"arac": a["name"], **args}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps(res, ensure_ascii=False)},
            {"role": "assistant", "content": ozet},
        ]
        return {"id": f"termux-{a['grup']}-{idx}", "domain": a["grup"], "messages": msgs}

    # Çok adımlı (2-3 araçlı) gerçekçi senaryolar
    senaryo = rnd.randint(0, 5)
    if senaryo == 0:  # Pil -> parlaklık -> bildirim
        _, _, r1, o1 = _ornek_uret("pil_durumu", rnd)
        v = rnd.choice([30, 45, 60, 80])
        bas = rnd.choice(BASLIKLAR)
        q = f"Önce pil durumuma bak, sonra ekran parlaklığını {v} yap ve '{bas}' başlığıyla bana özet bildirim gönder."
        msgs = [
            {"role": "user", "content": q},
            {"role": "assistant", "content": json.dumps({"arac": "pil_durumu"}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps(r1, ensure_ascii=False)},
            {"role": "assistant", "content": json.dumps({"arac": "parlaklik", "deger": v}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps({"ok": True, "brightness": v}, ensure_ascii=False)},
            {"role": "assistant", "content": json.dumps({"arac": "bildirim_gonder", "baslik": bas, "icerik": o1}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps({"ok": True}, ensure_ascii=False)},
            {"role": "assistant", "content": f"{o1} Ekran parlaklığı {v} yapıldı ve '{bas}' bildirimi gönderildi."},
        ]
        return {"id": f"termux-cihaz-zincir-{idx}", "domain": "cihaz", "messages": msgs}

    if senaryo == 1:  # Wi-Fi -> panoya kopyala -> balon
        _, _, r1, o1 = _ornek_uret("wifi_bilgi", rnd)
        q = "Bağlı Wi-Fi IP adresime bak, IP'yi panoya kopyala ve ekranda balonla göster."
        ip = r1["ip"]
        msgs = [
            {"role": "user", "content": q},
            {"role": "assistant", "content": json.dumps({"arac": "wifi_bilgi"}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps(r1, ensure_ascii=False)},
            {"role": "assistant", "content": json.dumps({"arac": "panoya_kopyala", "metin": ip}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps({"ok": True}, ensure_ascii=False)},
            {"role": "assistant", "content": json.dumps({"arac": "balon", "metin": f"IP kopyalandı: {ip}"}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps({"ok": True}, ensure_ascii=False)},
            {"role": "assistant", "content": f"{o1} IP adresi ({ip}) panoya kopyalandı ve ekranda gösterildi."},
        ]
        return {"id": f"termux-ag-zincir-{idx}", "domain": "ag_konum", "messages": msgs}

    if senaryo == 2:  # Kamera bilgi -> fotoğraf çek -> medya tara
        fn = rnd.choice(["kazi.jpg", "belge.jpg", "not.jpg", "ekran.jpg"])
        cam = rnd.choice([0, 1])
        q = f"Kameraları kontrol et, {cam} numaralı kamerayla {fn} fotoğrafı çek ve galeriye tanıt."
        msgs = [
            {"role": "user", "content": q},
            {"role": "assistant", "content": json.dumps({"arac": "kamera_bilgi"}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps([{"id": "0", "facing": "back"}, {"id": "1", "facing": "front"}], ensure_ascii=False)},
            {"role": "assistant", "content": json.dumps({"arac": "foto_cek", "dosya": fn, "kamera": cam}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps({"ok": True, "file": fn}, ensure_ascii=False)},
            {"role": "assistant", "content": json.dumps({"arac": "medya_tara", "yol": fn}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps({"ok": True, "scanned": 1}, ensure_ascii=False)},
            {"role": "assistant", "content": f"{cam} numaralı kamerayla {fn} çekildi ve galeriye tanıtıldı."},
        ]
        return {"id": f"termux-kamera-zincir-{idx}", "domain": "ses_kamera", "messages": msgs}

    if senaryo == 3:  # SAF klasörler -> belge oluştur -> belge yaz
        u = rnd.choice(SAF_URILER[:4])
        fn = rnd.choice(["gunluk.txt", "kazi_notu.md", "ozet.txt", "liste.txt"])
        mt = rnd.choice(METINLER)
        doc_u = u.replace("/tree/", "/document/") + "%2F" + fn
        q = f"İzinli SAF klasörlerine bak, {u} içinde {fn} dosyası oluşturup '{mt}' yaz."
        msgs = [
            {"role": "user", "content": q},
            {"role": "assistant", "content": json.dumps({"arac": "klasorler"}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps([{"name": "Notlar", "uri": u}], ensure_ascii=False)},
            {"role": "assistant", "content": json.dumps({"arac": "belge_olustur", "uri": u, "ad": fn, "tur": "text/plain"}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps({"uri": doc_u}, ensure_ascii=False)},
            {"role": "assistant", "content": json.dumps({"arac": "belge_yaz", "uri": doc_u, "icerik": mt}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps({"ok": True}, ensure_ascii=False)},
            {"role": "assistant", "content": f"{fn} oluşturuldu ve metin içine yazıldı ({doc_u})."},
        ]
        return {"id": f"termux-saf-zincir-{idx}", "domain": "saf_klasor", "messages": msgs}

    if senaryo == 4:  # SMS listele -> sesli oku
        n = rnd.choice([1, 2, 3])
        _, _, r1, _ = _ornek_uret("sms_listele", rnd)
        body = r1[0]["body"]
        q = f"Son {n} gelen SMS mesajıma bak ve sonuncusunu Türkçe olarak sesli oku."
        msgs = [
            {"role": "user", "content": q},
            {"role": "assistant", "content": json.dumps({"arac": "sms_listele", "sayi": n, "tur": "gelen"}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps(r1, ensure_ascii=False)},
            {"role": "assistant", "content": json.dumps({"arac": "sesli_oku", "metin": body, "dil": "turkce"}, ensure_ascii=False)},
            {"role": "tool", "content": json.dumps({"ok": True}, ensure_ascii=False)},
            {"role": "assistant", "content": f"Son gelen SMS ({r1[0]['sender']}): '{body}' sesli okundu."},
        ]
        return {"id": f"termux-telefon-zincir-{idx}", "domain": "telefon", "messages": msgs}

    # senaryo == 5: Padros ekosistem (ae güncelle -> yedek gönder -> titret)
    q = "Padros Termux paketlerini ae ile güncelle, şifreli yedeği GitHub'a gönder ve bitince 400 ms titret."
    msgs = [
        {"role": "user", "content": q},
        {"role": "assistant", "content": json.dumps({"arac": "paket_yonet", "islem": "guncelle"}, ensure_ascii=False)},
        {"role": "tool", "content": json.dumps({"ok": True, "updated": 2}, ensure_ascii=False)},
        {"role": "assistant", "content": json.dumps({"arac": "padros_yedek", "islem": "gonder"}, ensure_ascii=False)},
        {"role": "tool", "content": json.dumps({"ok": True, "repo": "termux-yedek"}, ensure_ascii=False)},
        {"role": "assistant", "content": json.dumps({"arac": "titret", "sure_ms": 400}, ensure_ascii=False)},
        {"role": "tool", "content": json.dumps({"ok": True, "duration_ms": 400}, ensure_ascii=False)},
        {"role": "assistant", "content": "Paketler güncellendi, şifreli yedek GitHub'a gönderildi ve 400 ms titreşimle bildirildi."},
    ]
    return {"id": f"termux-padros-zincir-{idx}", "domain": "padros", "messages": msgs}


def main():
    t0 = time.time()
    tok = Tokenizer.from_file(TOK_YOL)
    tok_sha = hashlib.sha256(open(TOK_YOL, "rb").read()).hexdigest()

    # Hedefler: 100M train (10 parça × 10M), 2M val, 2M test
    HEDEF_TRAIN = 100_000_000
    HEDEF_VAL = 2_000_000
    HEDEF_TEST = 2_000_000
    PARCA_HEDEF = HEDEF_TRAIN // 10

    # Önce 4000 örnekte ortalama token/diyalog ölç (tam token sayımını toplu encode_batch ile hızlandır!)
    rnd = random.Random(20261231)
    arac_params = collections.defaultdict(set)
    sayim = {"train": {"diyalog": 0, "token": 0, "alanlar": collections.Counter()},
             "validation": {"diyalog": 0, "token": 0, "alanlar": collections.Counter()},
             "test": {"diyalog": 0, "token": 0, "alanlar": collections.Counter()}}

    def bolum_yaz(bolum_ad, dosyalar_hedefler, seed_offset):
        r = random.Random(20261231 + seed_offset)
        idx = 0
        for yol, hedef_tok in dosyalar_hedefler:
            top_tok = 0
            with open(yol, "w", encoding="utf-8") as f:
                while top_tok < hedef_tok:
                    batch = [diyalog_uret(r, idx + k) for k in range(512)]
                    idx += 512
                    metinler = [m["content"] for d in batch for m in d["messages"]]
                    encs = tok.encode_batch(metinler, add_special_tokens=False)
                    pos = 0
                    for d in batch:
                        n_msg = len(d["messages"])
                        d_tok = sum(len(e.ids) for e in encs[pos:pos + n_msg])
                        pos += n_msg
                        for m in d["messages"]:
                            if m["role"] == "assistant" and m["content"].startswith('{"arac":'):
                                obj = json.loads(m["content"])
                                arac_params[obj["arac"]].add(tuple(sorted(k for k in obj if k != "arac")))
                        f.write(json.dumps(d, ensure_ascii=False) + "\n")
                        top_tok += d_tok
                        sayim[bolum_ad]["diyalog"] += 1
                        sayim[bolum_ad]["token"] += d_tok
                        sayim[bolum_ad]["alanlar"][d["domain"]] += d_tok
                        if top_tok >= hedef_tok:
                            break
            print(f"  {yol.name}: {top_tok:,} token ({time.time()-t0:.1f} sn)", flush=True)

    train_hedefler = [(CIKIS / f"train-{i:02d}.jsonl", PARCA_HEDEF) for i in range(10)]
    bolum_yaz("train", train_hedefler, 100)
    bolum_yaz("validation", [(CIKIS / "validation.jsonl", HEDEF_VAL)], 2000)
    bolum_yaz("test", [(CIKIS / "test.jsonl", HEDEF_TEST)], 3000)

    # araclar.json + araclar_sema.json + sayim.json + SHA256SUMS
    arac_ozet = {k: [list(x) for x in sorted(v)] for k, v in sorted(arac_params.items())}
    json.dump(arac_ozet, open(CIKIS / "araclar.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(ARACLAR, open(CIKIS / "araclar_sema.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for b in sayim.values():
        b["alanlar"] = dict(sorted(b["alanlar"].items()))
    sayim_out = {"tokenizer_sha256": tok_sha, "sure_sn": round(time.time() - t0, 1), **sayim}
    json.dump(sayim_out, open(CIKIS / "sayim.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    sums = []
    for p in sorted(CIKIS.glob("*.jsonl")) + [CIKIS / "araclar.json", CIKIS / "araclar_sema.json", CIKIS / "sayim.json"]:
        h = hashlib.sha256()
        with open(p, "rb") as fp:
            for chunk in iter(lambda: fp.read(1 << 20), b""):
                h.update(chunk)
        sums.append(f"{h.hexdigest()}  {p.name}")
    (CIKIS / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print(f"TAMAM: train={sayim['train']['token']:,} ({sayim['train']['diyalog']:,} diyalog), "
          f"val={sayim['validation']['token']:,}, test={sayim['test']['token']:,} | {time.time()-t0:.1f} sn")

if __name__ == "__main__":
    main()
