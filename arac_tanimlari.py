"""Padros Termux (56 ajan/Termux:API + 6 Padros ekosistem aracı) şemaları ve üreticileri.
Her araç:
  - name: sade ASCII araç adı (Needle 3 kuralı: ortak ön ek yok, kısa ad)
  - grup: ajan/komutlar.txt grubu (6-12 araçlık pencere seçimi için)
  - ajan_komut: gerçek `ajan ...` veya Padros Termux karşılığı
  - description: kısa Türkçe açıklama
  - parameters: OpenAI / Cactus Needle 3 uyumlu JSON şeması
"""
import random

ARACLAR = [
    # --- 1) CİHAZ ---
    {
        "name": "pil_durumu", "grup": "cihaz", "ajan": "ajan pil",
        "description": "Telefonun pil yüzdesini, şarj durumunu ve sıcaklığını gösterir.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "parlaklik", "grup": "cihaz", "ajan": "ajan parlaklık",
        "description": "Ekran parlaklığını 0-255 arası değere veya otomatik moda ayarlar.",
        "parameters": {
            "type": "object",
            "properties": {
                "deger": {"type": "integer", "minimum": 0, "maximum": 255, "description": "0 ile 255 arası parlaklık değeri"},
                "otomatik": {"type": "boolean", "description": "Otomatik parlaklık için true"},
            },
            "required": [],
        },
    },
    {
        "name": "fener", "grup": "cihaz", "ajan": "ajan fener",
        "description": "Telefonun fenerini açar veya kapatır.",
        "parameters": {
            "type": "object",
            "properties": {"durum": {"type": "string", "enum": ["ac", "kapat"], "description": "Fener durumu"}},
            "required": ["durum"],
        },
    },
    {
        "name": "titret", "grup": "cihaz", "ajan": "ajan titret",
        "description": "Telefonu belirtilen milisaniye kadar titretir.",
        "parameters": {
            "type": "object",
            "properties": {
                "sure_ms": {"type": "integer", "minimum": 50, "maximum": 10000, "description": "Titreşim süresi (ms)"},
                "zorla": {"type": "boolean", "description": "Sessiz modda da titretsin"},
            },
            "required": [],
        },
    },
    {
        "name": "ses_ayarla", "grup": "cihaz", "ajan": "ajan ses",
        "description": "Telefonun ses düzeylerini gösterir veya belirli kanalı ayarlar.",
        "parameters": {
            "type": "object",
            "properties": {
                "kanal": {"type": "string", "enum": ["muzik", "zil", "bildirim", "alarm", "sistem", "arama"], "description": "Ses kanalı"},
                "duzey": {"type": "integer", "minimum": 0, "maximum": 15, "description": "Hedef ses düzeyi"},
            },
            "required": [],
        },
    },
    {
        "name": "ses_bilgi", "grup": "cihaz", "ajan": "ajan ses-bilgi",
        "description": "Bluetooth/kablolu kulaklık ve ses donanımı bilgisini verir.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "sensor_oku", "grup": "cihaz", "ajan": "ajan sensör",
        "description": "Telefon sensörlerini listeler, okur veya açık sensörleri temizler.",
        "parameters": {
            "type": "object",
            "properties": {
                "islem": {"type": "string", "enum": ["liste", "oku", "temizle"], "description": "Sensör işlemi"},
                "ad": {"type": "string", "description": "Sensör adı (ör. light, accelerometer)"},
                "sayi": {"type": "integer", "minimum": 1, "maximum": 100, "description": "Ölçüm sayısı"},
            },
            "required": ["islem"],
        },
    },
    {
        "name": "duvarkagidi", "grup": "cihaz", "ajan": "ajan duvarkağıdı",
        "description": "Ana ekran veya kilit ekranı duvar kâğıdını dosya ya da URL ile değiştirir.",
        "parameters": {
            "type": "object",
            "properties": {
                "dosya": {"type": "string", "description": "Yerel resim dosya yolu"},
                "adres": {"type": "string", "description": "İnternet resim URL'si"},
                "kilit": {"type": "boolean", "description": "Kilit ekranı için true"},
            },
            "required": [],
        },
    },
    {
        "name": "parmakizi", "grup": "cihaz", "ajan": "ajan parmakizi",
        "description": "Kullanıcıdan parmak izi doğrulaması ister.",
        "parameters": {
            "type": "object",
            "properties": {
                "baslik": {"type": "string", "description": "Pencere başlığı"},
                "aciklama": {"type": "string", "description": "Açıklama metni"},
            },
            "required": [],
        },
    },
    {
        "name": "kizilotesi", "grup": "cihaz", "ajan": "ajan kızılötesi",
        "description": "Kızılötesi kumanda sinyali gönderir veya desteklenen frekansları gösterir.",
        "parameters": {
            "type": "object",
            "properties": {
                "islem": {"type": "string", "enum": ["gonder", "bilgi"], "description": "Gönder veya frekans bilgisi"},
                "frekans": {"type": "integer", "minimum": 20000, "maximum": 60000, "description": "Taşıyıcı frekans (Hz)"},
                "desen": {"type": "string", "description": "Virgüllü mikrosaniye deseni"},
            },
            "required": ["islem"],
        },
    },
    {
        "name": "nfc_islem", "grup": "cihaz", "ajan": "ajan nfc",
        "description": "NFC etiketi okur veya etikete metin yazar.",
        "parameters": {
            "type": "object",
            "properties": {
                "islem": {"type": "string", "enum": ["oku_kisa", "oku_tam", "yaz"], "description": "NFC işlemi"},
                "metin": {"type": "string", "description": "Etikete yazılacak metin"},
            },
            "required": ["islem"],
        },
    },
    {
        "name": "usb_aygit", "grup": "cihaz", "ajan": "ajan usb",
        "description": "Takılı USB aygıtlarını listeler veya erişim izni ister.",
        "parameters": {
            "type": "object",
            "properties": {
                "islem": {"type": "string", "enum": ["liste", "izin"], "description": "Listele veya izin iste"},
                "aygit": {"type": "string", "description": "USB aygıt yolu"},
            },
            "required": ["islem"],
        },
    },
    # --- 2) EKRAN VE BİLDİRİM ---
    {
        "name": "balon", "grup": "ekran_bildirim", "ajan": "ajan balon",
        "description": "Ekranda kısa süre görünen toast mesajı gösterir.",
        "parameters": {
            "type": "object",
            "properties": {
                "metin": {"type": "string", "description": "Gösterilecek kısa yazı"},
                "konum": {"type": "string", "enum": ["ust", "orta", "alt"], "description": "Ekran konumu"},
                "kisa": {"type": "boolean", "description": "Daha kısa süre için true"},
                "renk": {"type": "string", "description": "Yazı rengi"},
                "zemin": {"type": "string", "description": "Arka plan rengi"},
            },
            "required": ["metin"],
        },
    },
    {
        "name": "bildirim_gonder", "grup": "ekran_bildirim", "ajan": "ajan bildirim",
        "description": "Android bildirim çubuğunda başlık ve içerikli bildirim gösterir.",
        "parameters": {
            "type": "object",
            "properties": {
                "baslik": {"type": "string", "description": "Bildirim başlığı"},
                "icerik": {"type": "string", "description": "Bildirim metni"},
                "kimlik": {"type": "string", "description": "Bildirim kimliği"},
                "oncelik": {"type": "string", "enum": ["en-yuksek", "yuksek", "normal", "dusuk", "en-dusuk"]},
                "ses": {"type": "boolean", "description": "Bildirim sesi çalsın"},
                "sabit": {"type": "boolean", "description": "Kaydırınca gitmesin"},
                "kanal": {"type": "string", "description": "Bildirim kanalı kimliği"},
            },
            "required": ["baslik", "icerik"],
        },
    },
    {
        "name": "bildirimler", "grup": "ekran_bildirim", "ajan": "ajan bildirimler",
        "description": "Ekrandaki bütün aktif bildirimleri listeler.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "bildirim_sil", "grup": "ekran_bildirim", "ajan": "ajan bildirim-sil",
        "description": "Belirtilen kimliğe sahip bildirimi kaldırır.",
        "parameters": {
            "type": "object",
            "properties": {"kimlik": {"type": "string", "description": "Kaldırılacak bildirimin kimliği"}},
            "required": ["kimlik"],
        },
    },
    {
        "name": "bildirim_kanali", "grup": "ekran_bildirim", "ajan": "ajan bildirim-kanalı",
        "description": "Android bildirim kanalı açar veya siler.",
        "parameters": {
            "type": "object",
            "properties": {
                "islem": {"type": "string", "enum": ["ac", "sil"]},
                "kimlik": {"type": "string", "description": "Kanal kimliği"},
                "ad": {"type": "string", "description": "Kanal adı (tek sözcük)"},
            },
            "required": ["islem", "kimlik"],
        },
    },
    {
        "name": "diyalog_sor", "grup": "ekran_bildirim", "ajan": "ajan sor",
        "description": "Ekranda pencere açıp kullanıcıdan metin, onay, seçim, tarih, saat veya konuşma alır.",
        "parameters": {
            "type": "object",
            "properties": {
                "tur": {"type": "string", "enum": ["metin", "onay", "tek", "coklu", "acilir", "liste", "sayac", "tarih", "saat", "konusma"]},
                "baslik": {"type": "string", "description": "Pencere başlığı"},
                "ipucu": {"type": "string", "description": "İpucu yazısı"},
                "secenekler": {"type": "string", "description": "Virgüllü seçenek listesi"},
                "parola": {"type": "boolean", "description": "Gizli parola girişi"},
            },
            "required": ["tur"],
        },
    },
    # --- 3) PANO VE PAYLAŞIM ---
    {
        "name": "pano_oku", "grup": "pano_paylasim", "ajan": "ajan pano",
        "description": "Android panosundaki mevcut metni okur.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "panoya_kopyala", "grup": "pano_paylasim", "ajan": "ajan kopyala",
        "description": "Verilen metni Android panosuna kopyalar.",
        "parameters": {
            "type": "object",
            "properties": {"metin": {"type": "string", "description": "Panoya kopyalanacak metin"}},
            "required": ["metin"],
        },
    },
    {
        "name": "dosya_paylas", "grup": "pano_paylasim", "ajan": "ajan paylaş",
        "description": "Dosyayı veya metni başka Android uygulamasına açar, gönderir veya düzenletir.",
        "parameters": {
            "type": "object",
            "properties": {
                "dosya": {"type": "string", "description": "Paylaşılacak dosya yolu"},
                "islem": {"type": "string", "enum": ["ac", "gonder", "duzenle"]},
                "varsayilan": {"type": "boolean", "description": "Varsayılan uygulamayla aç"},
            },
            "required": ["dosya"],
        },
    },
    {
        "name": "dosya_indir", "grup": "pano_paylasim", "ajan": "ajan indir",
        "description": "Android indirme yöneticisiyle verilen URL'den dosya indirir.",
        "parameters": {
            "type": "object",
            "properties": {
                "adres": {"type": "string", "description": "İndirilecek URL"},
                "baslik": {"type": "string", "description": "Bildirim başlığı"},
                "yer": {"type": "string", "description": "Hedef dosya yolu"},
            },
            "required": ["adres"],
        },
    },
    {
        "name": "dosya_sec", "grup": "pano_paylasim", "ajan": "ajan dosya-seç",
        "description": "Android dosya seçici açıp seçilen dosyayı hedef yola kopyalar.",
        "parameters": {
            "type": "object",
            "properties": {"hedef": {"type": "string", "description": "Kaydedilecek hedef dosya adı"}},
            "required": ["hedef"],
        },
    },
    {
        "name": "medya_tara", "grup": "pano_paylasim", "ajan": "ajan medya-tara",
        "description": "Dosya veya klasörleri Android galeri ve müzik listesine tanıtır.",
        "parameters": {
            "type": "object",
            "properties": {
                "yol": {"type": "string", "description": "Taranacak dosya veya klasör yolu"},
                "alt": {"type": "boolean", "description": "Alt klasörleri de tara"},
            },
            "required": ["yol"],
        },
    },
    # --- 4) SES VE KAMERA ---
    {
        "name": "muzik_calar", "grup": "ses_kamera", "ajan": "ajan müzik",
        "description": "Ses dosyasını çalar, duraklatır, durdurur veya çalan bilgisini gösterir.",
        "parameters": {
            "type": "object",
            "properties": {
                "komut": {"type": "string", "enum": ["cal", "duraklat", "dur", "bilgi"]},
                "dosya": {"type": "string", "description": "Çalınacak ses dosyası"},
            },
            "required": ["komut"],
        },
    },
    {
        "name": "ses_kayit", "grup": "ses_kamera", "ajan": "ajan kayıt",
        "description": "Mikrofondan ses kaydı başlatır, bilgisini gösterir veya bitirir.",
        "parameters": {
            "type": "object",
            "properties": {
                "islem": {"type": "string", "enum": ["baslat", "bilgi", "bitir"]},
                "dosya": {"type": "string", "description": "Kayıt dosya yolu"},
                "sure_sn": {"type": "integer", "minimum": 0, "maximum": 7200, "description": "Kayıt süresi (saniye, 0 sınırsız)"},
                "kodlama": {"type": "string", "enum": ["aac", "opus", "amr_wb", "amr_nb"]},
            },
            "required": ["islem"],
        },
    },
    {
        "name": "sesli_oku", "grup": "ses_kamera", "ajan": "ajan konuş",
        "description": "Verilen metni Android konuşma motoruyla sesli okur.",
        "parameters": {
            "type": "object",
            "properties": {
                "metin": {"type": "string", "description": "Seslendirilecek yazı"},
                "dil": {"type": "string", "enum": ["turkce", "ingilizce", "almanca", "fransizca", "arapca"]},
                "hiz": {"type": "number", "minimum": 0.25, "maximum": 3.0},
                "kanal": {"type": "string", "enum": ["muzik", "bildirim", "alarm", "zil", "sistem"]},
            },
            "required": ["metin"],
        },
    },
    {
        "name": "ses_motorlari", "grup": "ses_kamera", "ajan": "ajan ses-motorları",
        "description": "Telefonda yüklü konuşma (TTS) motorlarını listeler.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "dinle", "grup": "ses_kamera", "ajan": "ajan dinle",
        "description": "Mikrofondan İngilizce konuşmayı yazıya çevirir (Türkçe için diyalog_sor konusma önerilir).",
        "parameters": {
            "type": "object",
            "properties": {"anlik": {"type": "boolean", "description": "Ara sonuçları anlık yaz"}},
            "required": [],
        },
    },
    {
        "name": "foto_cek", "grup": "ses_kamera", "ajan": "ajan foto",
        "description": "Telefon kamerasıyla fotoğraf çekip belirtilen yola kaydeder.",
        "parameters": {
            "type": "object",
            "properties": {
                "dosya": {"type": "string", "description": "Kaydedilecek JPEG dosya yolu"},
                "kamera": {"type": "integer", "minimum": 0, "maximum": 4, "description": "Kamera numarası (0 arka, 1 ön)"},
            },
            "required": ["dosya"],
        },
    },
    {
        "name": "kamera_bilgi", "grup": "ses_kamera", "ajan": "ajan kamera",
        "description": "Telefon kameralarının numaralarını, yönünü ve çözünürlüklerini listeler.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    # --- 5) TELEFON ---
    {
        "name": "telefon_ara", "grup": "telefon", "ajan": "ajan telefonla",
        "description": "Verilen telefon numarasını arar.",
        "parameters": {
            "type": "object",
            "properties": {"numara": {"type": "string", "description": "Aranacak telefon numarası"}},
            "required": ["numara"],
        },
    },
    {
        "name": "arama_gecmisi", "grup": "telefon", "ajan": "ajan aramalar",
        "description": "Son gelen, giden ve cevapsız aramaları listeler.",
        "parameters": {
            "type": "object",
            "properties": {
                "sayi": {"type": "integer", "minimum": 1, "maximum": 100},
                "atla": {"type": "integer", "minimum": 0, "maximum": 500},
            },
            "required": [],
        },
    },
    {
        "name": "rehber_listele", "grup": "telefon", "ajan": "ajan rehber",
        "description": "Rehberdeki kişileri ve numaralarını listeler.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "sms_listele", "grup": "telefon", "ajan": "ajan sms",
        "description": "Telefonun SMS mesajlarını veya konuşmalarını listeler.",
        "parameters": {
            "type": "object",
            "properties": {
                "sayi": {"type": "integer", "minimum": 1, "maximum": 100},
                "kimden": {"type": "string", "description": "Belirli gönderici numarası"},
                "tur": {"type": "string", "enum": ["hepsi", "gelen", "giden", "taslak"]},
                "konusmalar": {"type": "boolean", "description": "Konuşma listesi görünümü"},
            },
            "required": [],
        },
    },
    {
        "name": "sms_gonder", "grup": "telefon", "ajan": "ajan sms-gönder",
        "description": "Belirtilen numaraya SMS mesajı gönderir.",
        "parameters": {
            "type": "object",
            "properties": {
                "kime": {"type": "string", "description": "Alıcı telefon numarası"},
                "metin": {"type": "string", "description": "Gönderilecek SMS metni"},
                "hat": {"type": "integer", "minimum": 0, "maximum": 1, "description": "SIM yuvası (0 veya 1)"},
            },
            "required": ["kime", "metin"],
        },
    },
    {
        "name": "hat_bilgi", "grup": "telefon", "ajan": "ajan hat",
        "description": "SIM kart, operatör ve mobil ağ türünü gösterir.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "hucre_bilgi", "grup": "telefon", "ajan": "ajan hücre",
        "description": "Çevredeki baz istasyonlarını ve sinyal gücünü gösterir.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    # --- 6) AĞ VE KONUM ---
    {
        "name": "wifi_bilgi", "grup": "ag_konum", "ajan": "ajan wifi",
        "description": "Bağlı Wi-Fi ağının adını, IP adresini, sinyalini ve hızını gösterir.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "wifi_tara", "grup": "ag_konum", "ajan": "ajan wifi-ağlar",
        "description": "Çevredeki taranmış Wi-Fi ağlarını listeler.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "wifi_guc", "grup": "ag_konum", "ajan": "ajan wifi-güç",
        "description": "Wi-Fi bağlantısını açar veya kapatır.",
        "parameters": {
            "type": "object",
            "properties": {"durum": {"type": "string", "enum": ["ac", "kapat"]}},
            "required": ["durum"],
        },
    },
    {
        "name": "konum_al", "grup": "ag_konum", "ajan": "ajan konum",
        "description": "Telefonun enlem, boylam ve konum bilgisini alır.",
        "parameters": {
            "type": "object",
            "properties": {
                "kaynak": {"type": "string", "enum": ["gps", "ag", "pasif"]},
                "istek": {"type": "string", "enum": ["bir", "son", "surekli"]},
            },
            "required": [],
        },
    },
    # --- 7) KLASÖR ERİŞİMİ (SAF) ---
    {
        "name": "klasor_izni", "grup": "saf_klasor", "ajan": "ajan klasör-izni",
        "description": "Android SAF ile klasör seçtirip erişim izni alır.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "klasorler", "grup": "saf_klasor", "ajan": "ajan klasörler",
        "description": "SAF erişim izni verilmiş klasörleri listeler.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "klasor_listele", "grup": "saf_klasor", "ajan": "ajan klasör-listele",
        "description": "Verilen SAF klasör URI içindeki dosya ve alt klasörleri listeler.",
        "parameters": {
            "type": "object",
            "properties": {"uri": {"type": "string", "description": "SAF klasör content:// URI"}},
            "required": ["uri"],
        },
    },
    {
        "name": "klasor_olustur", "grup": "saf_klasor", "ajan": "ajan klasör-oluştur",
        "description": "SAF klasör URI içinde yeni alt klasör oluşturur.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {"type": "string", "description": "Üst klasör URI"},
                "ad": {"type": "string", "description": "Yeni klasör adı"},
            },
            "required": ["uri", "ad"],
        },
    },
    {
        "name": "belge_olustur", "grup": "saf_klasor", "ajan": "ajan belge-oluştur",
        "description": "SAF klasöründe yeni boş belge oluşturur.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {"type": "string", "description": "Klasör URI"},
                "ad": {"type": "string", "description": "Yeni dosya adı"},
                "tur": {"type": "string", "description": "MIME türü (ör. text/plain)"},
            },
            "required": ["uri", "ad"],
        },
    },
    {
        "name": "belge_oku", "grup": "saf_klasor", "ajan": "ajan belge-oku",
        "description": "Verilen SAF belge URI içeriğini okur.",
        "parameters": {
            "type": "object",
            "properties": {"uri": {"type": "string", "description": "Belge URI"}},
            "required": ["uri"],
        },
    },
    {
        "name": "belge_yaz", "grup": "saf_klasor", "ajan": "ajan belge-yaz",
        "description": "Verilen SAF belge URI içine metin yazar.",
        "parameters": {
            "type": "object",
            "properties": {
                "uri": {"type": "string", "description": "Belge URI"},
                "icerik": {"type": "string", "description": "Yazılacak içerik"},
            },
            "required": ["uri", "icerik"],
        },
    },
    {
        "name": "belge_bilgi", "grup": "saf_klasor", "ajan": "ajan belge-bilgi",
        "description": "SAF dosya veya klasörünün boyut ve tür bilgisini verir.",
        "parameters": {
            "type": "object",
            "properties": {"uri": {"type": "string", "description": "Belge veya klasör URI"}},
            "required": ["uri"],
        },
    },
    {
        "name": "belge_sil", "grup": "saf_klasor", "ajan": "ajan belge-sil",
        "description": "Verilen SAF dosya veya klasörünü siler.",
        "parameters": {
            "type": "object",
            "properties": {"uri": {"type": "string", "description": "Silinecek URI"}},
            "required": ["uri"],
        },
    },
    # --- 8) OTOMASYON, GÜVENLİK VE PADROS TERMUX ---
    {
        "name": "gorev_zamanla", "grup": "otomasyon", "ajan": "ajan zamanla",
        "description": "Betiği belirli aralık ve koşullarla zamanlar, bekleyenleri listeler veya iptal eder.",
        "parameters": {
            "type": "object",
            "properties": {
                "islem": {"type": "string", "enum": ["ekle", "bekleyenler", "iptal", "hepsini_iptal"]},
                "betik": {"type": "string", "description": "Çalıştırılacak betik yolu"},
                "no": {"type": "integer", "minimum": 0, "maximum": 999},
                "aralik_ms": {"type": "integer", "minimum": 900000, "maximum": 86400000},
                "ag": {"type": "string", "enum": ["herhangi", "sinirsiz", "mobil", "gerekmez"]},
                "sarjda": {"type": "boolean"},
            },
            "required": ["islem"],
        },
    },
    {
        "name": "anahtar_deposu", "grup": "otomasyon", "ajan": "ajan anahtar",
        "description": "Android keystore içinde anahtar listeler, üretir, imzalar veya siler.",
        "parameters": {
            "type": "object",
            "properties": {
                "islem": {"type": "string", "enum": ["listele", "uret", "sil"]},
                "ad": {"type": "string", "description": "Anahtar adı"},
                "tur": {"type": "string", "enum": ["rsa", "ec"]},
                "boyut": {"type": "integer", "minimum": 256, "maximum": 4096},
            },
            "required": ["islem"],
        },
    },
    {
        "name": "api_servis", "grup": "otomasyon", "ajan": "ajan servis-aç / servis-kapat",
        "description": "Termux:API arka plan servisini başlatır veya durdurur.",
        "parameters": {
            "type": "object",
            "properties": {"durum": {"type": "string", "enum": ["ac", "kapat"]}},
            "required": ["durum"],
        },
    },
    {
        "name": "paket_yonet", "grup": "padros", "ajan": "ae",
        "description": "Padros Termux paket yöneticisi ae ile paket arar, kurar, kaldırır veya günceller.",
        "parameters": {
            "type": "object",
            "properties": {
                "islem": {"type": "string", "enum": ["kur", "kaldir", "ara", "guncelle"]},
                "paket": {"type": "string", "description": "Paket adı (ör. hilal, mehtap, izci, psifre, ajan)"},
            },
            "required": ["islem"],
        },
    },
    {
        "name": "padros_yedek", "grup": "padros", "ajan": "yedek",
        "description": "Termux ortamını şifreli olarak GitHub gizli deposuna yedekler veya geri alır.",
        "parameters": {
            "type": "object",
            "properties": {"islem": {"type": "string", "enum": ["gonder", "al", "durum"]}},
            "required": ["islem"],
        },
    },
    {
        "name": "padros_durum", "grup": "padros", "ajan": "durum / guncelle / masaustu",
        "description": "termux-padros durumunu kontrol eder, sistemi günceller veya tmux masaüstünü açıp kapatır.",
        "parameters": {
            "type": "object",
            "properties": {"islem": {"type": "string", "enum": ["durum", "guncelle", "masaustu_ac", "masaustu_kapat"]}},
            "required": ["islem"],
        },
    },
    {
        "name": "hilal_tarayici", "grup": "padros", "ajan": "gez",
        "description": "Hilal terminal tarayıcısı ile web adresini Tor üzerinden veya doğrudan açar.",
        "parameters": {
            "type": "object",
            "properties": {
                "adres": {"type": "string", "description": "Açılacak web adresi"},
                "torsuz": {"type": "boolean", "description": "Tor olmadan doğrudan aç"},
            },
            "required": ["adres"],
        },
    },
    {
        "name": "izci_sorgula", "grup": "padros", "ajan": "izci",
        "description": "izci OSINT aracıyla alan adı, IP veya kullanıcı adı sorgular.",
        "parameters": {
            "type": "object",
            "properties": {
                "tur": {"type": "string", "enum": ["kullanici", "alan", "ip", "foto"]},
                "hedef": {"type": "string", "description": "Sorgulanacak hedef"},
            },
            "required": ["tur", "hedef"],
        },
    },
    {
        "name": "yerel_paylas", "grup": "padros", "ajan": "paylas",
        "description": "Dosyayı yerel ağda QR kodlu geçici HTTP bağlantısıyla paylaşır.",
        "parameters": {
            "type": "object",
            "properties": {"dosya": {"type": "string", "description": "Paylaşılacak yerel dosya yolu"}},
            "required": ["dosya"],
        },
    },
]

ARAC_BY_NAME = {a["name"]: a for a in ARACLAR}
GRUPLAR = sorted({a["grup"] for a in ARACLAR})
print(f"Tanımlı araç sayısı: {len(ARACLAR)}, gruplar ({len(GRUPLAR)}): {GRUPLAR}")
