import re
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, font

from veritabani import Veritabani
from sehirler import ILLER, turkce_baslik, plaka_bul, sadelestir

class SaatciUygulamasi(tk.Tk):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.title("Saatçi Yönetim Sistemi")
        self.geometry("1200x700")

        # Tablo satırlarının yüksekliğini yazı boyutuna göre ayarla
        yazi = font.nametofont("TkDefaultFont")
        stil = ttk.Style(self)
        stil.configure("Treeview", rowheight=yazi.metrics("linespace") + 8)

        sekmeler = ttk.Notebook(self)
        sekmeler.pack(fill="both", expand=True, padx=10, pady=10)

        for baslik in ("Saat Arama", "Müşteriler", "Satışlar", "Tamirler"):
            if baslik == "Saat Arama":
                sekme = SaatSekmesi(sekmeler, db)
            elif baslik == "Müşteriler":
                sekme = MusteriSekmesi(sekmeler, db)
            elif baslik == "Satışlar":
                sekme = SatisSekmesi(sekmeler, db)
            elif baslik == "Satışlar":
                sekme = SatisSekmesi(sekmeler, db)
            else:
                sekme = TamirSekmesi(sekmeler, db)
            sekmeler.add(sekme, text=baslik)

        self.protocol("WM_DELETE_WINDOW", self.kapat)

    def kapat(self):
        self.db.kapat()
        self.destroy()


def sutunlari_ayarla(tablo):
    """Her sütunun genişliğini, içindeki en uzun yazıya göre ayarlar."""
    yazi = font.nametofont("TkDefaultFont")
    baslik_yazisi = font.nametofont("TkHeadingFont")
    for sutun in tablo["columns"]:
        genislik = baslik_yazisi.measure(sutun)
        for satir in tablo.get_children():
            deger = str(tablo.set(satir, sutun))
            genislik = max(genislik, yazi.measure(deger))
        tablo.column(sutun, width=genislik + 20, minwidth=genislik + 20)

def fiyat_oku(metin):
    """Boş kutu -> None (filtre yok). Sayı -> float. Geçersizse ValueError."""
    metin = metin.strip().replace(",", ".")
    if metin == "":
        return None
    deger = float(metin)
    if deger < 0:
        raise ValueError
    return deger


class SaatSekmesi(ttk.Frame):
    def __init__(self, ebeveyn, db):
        super().__init__(ebeveyn, padding=10)
        self.db = db

        # Filtreler
        filtre = ttk.Frame(self)
        filtre.pack(fill="x")
        ttk.Label(filtre, text="Marka:").pack(side="left")
        self.marka = ttk.Entry(filtre, width=15)
        self.marka.pack(side="left", padx=5)
        self.marka.bind("<Return>", lambda olay: self.ara())
        ttk.Label(filtre, text="En düşük fiyat:").pack(side="left", padx=(15, 0))
        self.en_dusuk = ttk.Entry(filtre, width=10)
        self.en_dusuk.pack(side="left", padx=5)
        ttk.Label(filtre, text="En yüksek fiyat:").pack(side="left", padx=(15, 0))
        self.en_yuksek = ttk.Entry(filtre, width=10)
        self.en_yuksek.pack(side="left", padx=5)
        ttk.Button(filtre, text="Ara", command=self.ara).pack(side="left", padx=10)
        ttk.Button(filtre, text="Filtreleri Temizle", command=self.temizle).pack(side="left")
        self.en_dusuk.bind("<Return>", lambda olay: self.ara())
        self.en_yuksek.bind("<Return>", lambda olay: self.ara())

        self.bilgi = ttk.Label(self, text="", foreground="gray")
        self.bilgi.pack(anchor="w", pady=(8, 0))

        # Sonuç tablosu
        sutunlar = ("No", "Marka", "Model", "Tür", "Fiyat", "Stok")
        tablo_cercevesi = ttk.Frame(self)
        tablo_cercevesi.pack(fill="both", expand=True, pady=5)
        self.tablo = ttk.Treeview(tablo_cercevesi, columns=sutunlar, show="headings")
        for sutun in sutunlar:
            self.tablo.heading(sutun, text=sutun)
        dikey = ttk.Scrollbar(tablo_cercevesi, orient="vertical", command=self.tablo.yview)
        self.tablo.configure(yscrollcommand=dikey.set)
        dikey.pack(side="right", fill="y")
        self.tablo.pack(side="left", fill="both", expand=True)

        ttk.Label(filtre, text="(Boş bırakılan kutu filtre olarak kullanılmaz)",
                  foreground="gray").pack(side="left", padx=10)

        self.ara()

    def ara(self):
        try:
            en_dusuk = fiyat_oku(self.en_dusuk.get())
            en_yuksek = fiyat_oku(self.en_yuksek.get())
        except ValueError:
            messagebox.showwarning("Uyarı", "Fiyat kutularına 0 veya daha büyük bir sayı girin.")
            return
        if en_dusuk is not None and en_yuksek is not None and en_dusuk > en_yuksek:
            messagebox.showwarning("Uyarı", "En düşük fiyat, en yüksek fiyattan büyük olamaz.")
            return

        marka_metni = self.marka.get().strip()
        if marka_metni == "":
            # Marka filtresi yok
            satirlar = self.db.stoktaki_saatler(None, en_dusuk, en_yuksek)
            bilgi = f"Stokta {len(satirlar)} saat bulundu."
        else:
            markalar, benzer_mi = self.db.markalari_esle(marka_metni)
            satirlar = []
            for marka in markalar:
                satirlar += self.db.stoktaki_saatler(marka, en_dusuk, en_yuksek)
            satirlar.sort(key=lambda satir: (satir[1], satir[4]))   # marka, sonra fiyat

            if not markalar:
                bilgi = f"'{marka_metni}' adında bir marka bulunamadı."
            elif benzer_mi:
                bilgi = (f"'{marka_metni}' bulunamadı, benzer markalar gösteriliyor: "
                         f"{', '.join(markalar)}. Stokta {len(satirlar)} saat bulundu.")
            else:
                bilgi = f"Marka: {', '.join(markalar)}. Stokta {len(satirlar)} saat bulundu."

        self.tablo.delete(*self.tablo.get_children())
        for satir in satirlar:
            self.tablo.insert("", "end", values=satir)
        sutunlari_ayarla(self.tablo)
        self.bilgi.config(text=bilgi)

    def temizle(self):
        self.marka.delete(0, "end")
        self.en_dusuk.delete(0, "end")
        self.en_yuksek.delete(0, "end")
        self.ara()


def telefon_duzenle(metin):
    """Telefonu 0XXXXXXXXXX (11 hane) biçimine getirir. Geçersizse None döner."""
    rakamlar = re.sub(r"[\s\-()+]", "", metin)
    if not rakamlar.isdigit():
        return None
    if len(rakamlar) == 12 and rakamlar.startswith("90"):
        rakamlar = rakamlar[2:]
    if len(rakamlar) == 10 and not rakamlar.startswith("0"):
        rakamlar = "0" + rakamlar
    if len(rakamlar) == 11 and rakamlar.startswith("0"):
        return rakamlar
    return None


def eposta_gecerli_mi(metin):
    """E-posta boşsa ya da isim@alan.uzanti biçimindeyse True döner."""
    if metin == "":
        return True
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", metin) is not None


class MusteriSekmesi(ttk.Frame):
    def __init__(self, ebeveyn, db):
        super().__init__(ebeveyn, padding=10)
        self.db = db
        self.secili_no = None      # Tablodan seçilen müşterinin numarası

        # Arama satırı
        arama = ttk.Frame(self)
        arama.pack(fill="x")
        ttk.Label(arama, text="İsim / soyisim:").pack(side="left")
        self.aranan = ttk.Entry(arama, width=25)
        self.aranan.pack(side="left", padx=5)
        self.aranan.bind("<Return>", lambda olay: self.ara())
        ttk.Button(arama, text="Ara", command=self.ara).pack(side="left", padx=5)
        ttk.Button(arama, text="Tümünü Göster", command=self.tumunu_goster).pack(side="left")
        self.arama_bilgisi = ttk.Label(arama, text="", foreground="gray")
        self.arama_bilgisi.pack(side="left", padx=10)

        # Sonuç tablosu
        sutunlar = ("No", "İsim", "Soyisim", "Telefon", "E-posta", "İkametgah", "Kayıt tarihi")
        tablo_cercevesi = ttk.Frame(self)
        tablo_cercevesi.pack(fill="both", expand=True, pady=10)
        self.tablo = ttk.Treeview(tablo_cercevesi, columns=sutunlar, show="headings")
        for sutun in sutunlar:
            self.tablo.heading(sutun, text=sutun)
        yatay = ttk.Scrollbar(tablo_cercevesi, orient="horizontal", command=self.tablo.xview)
        dikey = ttk.Scrollbar(tablo_cercevesi, orient="vertical", command=self.tablo.yview)
        self.tablo.configure(xscrollcommand=yatay.set, yscrollcommand=dikey.set)
        yatay.pack(side="bottom", fill="x")
        dikey.pack(side="right", fill="y")
        self.tablo.pack(side="left", fill="both", expand=True)
        self.tablo.bind("<<TreeviewSelect>>", self.musteri_secildi)

        # Müşteri bilgileri formu
        form = ttk.LabelFrame(self, text="Müşteri bilgileri", padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="İsim:").grid(row=0, column=0, sticky="e", padx=5, pady=4)
        self.isim = ttk.Entry(form, width=25)
        self.isim.grid(row=0, column=1, padx=5, pady=4)
        ttk.Label(form, text="Soyisim:").grid(row=0, column=2, sticky="e", padx=5, pady=4)
        self.soyisim = ttk.Entry(form, width=25)
        self.soyisim.grid(row=0, column=3, padx=5, pady=4)

        ttk.Label(form, text="Telefon:").grid(row=1, column=0, sticky="e", padx=5, pady=4)
        self.telefon = ttk.Entry(form, width=25)
        self.telefon.grid(row=1, column=1, padx=5, pady=4)
        ttk.Label(form, text="E-posta:").grid(row=1, column=2, sticky="e", padx=5, pady=4)
        self.eposta = ttk.Entry(form, width=25)
        self.eposta.grid(row=1, column=3, padx=5, pady=4)

        ttk.Label(form, text="İl:").grid(row=2, column=0, sticky="e", padx=5, pady=4)
        self.il = ttk.Combobox(form, width=23, values=sorted(ILLER.values()))
        self.il.grid(row=2, column=1, padx=5, pady=4)
        ttk.Label(form, text="İlçe:").grid(row=2, column=2, sticky="e", padx=5, pady=4)
        self.ilce = ttk.Entry(form, width=25)
        self.ilce.grid(row=2, column=3, padx=5, pady=4)

        butonlar = ttk.Frame(form)
        butonlar.grid(row=0, column=4, rowspan=3, padx=20)
        ttk.Button(butonlar, text="Ekle", width=15, command=self.ekle).grid(row=0, column=0, padx=3, pady=3)
        ttk.Button(butonlar, text="Güncelle", width=15, command=self.guncelle).grid(row=0, column=1, padx=3, pady=3)
        ttk.Button(butonlar, text="Sil", width=15, command=self.sil).grid(row=1, column=0, padx=3, pady=3)
        ttk.Button(butonlar, text="Formu Temizle", width=15, command=self.temizle).grid(row=1, column=1, padx=3, pady=3)

        self.ara()
    
    def ara(self):
        metin = self.aranan.get().strip()
        satirlar = self.db.musteri_ara(metin)
        self.arama_bilgisi.config(text="")

        # Sonuç yoksa yazım hatası olabilir: benzer isimleri dene
        if not satirlar and metin:
            satirlar = self.db.musteri_benzer_ara(metin)
            if satirlar:
                self.arama_bilgisi.config(text=f"'{metin}' bulunamadı, benzer sonuçlar gösteriliyor.")
            else:
                self.arama_bilgisi.config(text=f"'{metin}' ile eşleşen müşteri bulunamadı.")

        self.tablo.delete(*self.tablo.get_children())
        for satir in satirlar:
            self.tablo.insert("", "end", values=satir)
        sutunlari_ayarla(self.tablo)
    
    def tumunu_goster(self):
        self.aranan.delete(0, "end")
        self.ara()

    def musteri_secildi(self, olay):
        """Tablodan bir müşteri seçilince bilgilerini forma doldurur."""
        secim = self.tablo.selection()
        if not secim:
            return
        no, isim, soyisim, telefon, eposta, ikametgah, _ = self.tablo.item(secim[0], "values")
        ilce, il = ikametgah.split(" / ")

        self.secili_no = int(no)
        for kutu, deger in ((self.isim, isim), (self.soyisim, soyisim), (self.telefon, telefon),
                            (self.eposta, eposta), (self.ilce, ilce)):
            kutu.delete(0, "end")
            kutu.insert(0, deger)
        self.il.set(il)

    def formu_oku(self):
        """Formu okur ve kontrol eder. Sorun varsa uyarı gösterip None döndürür."""
        isim = turkce_baslik(self.isim.get())
        soyisim = turkce_baslik(self.soyisim.get())
        telefon = self.telefon.get().strip()
        eposta = self.eposta.get().strip()
        ilce = turkce_baslik(self.ilce.get())

        if not (isim and soyisim and telefon and self.il.get().strip() and ilce):
            messagebox.showwarning("Uyarı", "İsim, soyisim, telefon, il ve ilçe zorunludur.")
            return None

        plaka = plaka_bul(self.il.get())
        if plaka is None:
            messagebox.showwarning("Uyarı", f"'{self.il.get()}' adında bir il bulunamadı.")
            return None
        il = ILLER[plaka]

        telefon = telefon_duzenle(telefon)
        if telefon is None:
            messagebox.showwarning("Uyarı", "Telefon numarası geçersiz.\n"
                                            "Örnek: 05321234567 veya 532 123 45 67")
            return None

        if not eposta_gecerli_mi(eposta):
            messagebox.showwarning("Uyarı", "E-posta geçersiz. Örnek: ad@mail.com\n"
                                            "E-posta bilinmiyorsa boş bırakın.")
            return None

        return isim, soyisim, telefon, eposta, plaka, il, ilce

    def ekle(self):
        bilgiler = self.formu_oku()
        if bilgiler is None:
            return
        try:
            yeni_no = self.db.musteri_ekle(*bilgiler)
        except Exception as hata:
            messagebox.showerror("Hata", f"Müşteri eklenemedi:\n{hata}")
            return

        messagebox.showinfo("Bilgi", f"{bilgiler[0]} {bilgiler[1]} eklendi. Müşteri numarası: {yeni_no}")
        self.temizle()
        self.tumunu_goster()

    def guncelle(self):
        if self.secili_no is None:
            messagebox.showwarning("Uyarı", "Önce tablodan bir müşteri seçin.")
            return
        bilgiler = self.formu_oku()
        if bilgiler is None:
            return
        try:
            self.db.musteri_guncelle(self.secili_no, *bilgiler)
        except Exception as hata:
            messagebox.showerror("Hata", f"Müşteri güncellenemedi:\n{hata}")
            return

        messagebox.showinfo("Bilgi", f"{bilgiler[0]} {bilgiler[1]} güncellendi.")
        self.temizle()
        self.ara()

    def sil(self):
        if self.secili_no is None:
            messagebox.showwarning("Uyarı", "Önce tablodan bir müşteri seçin.")
            return
        ad = f"{self.isim.get()} {self.soyisim.get()}"
        if not messagebox.askyesno("Onay", f"{ad} silinsin mi?"):
            return
        try:
            self.db.musteri_sil(self.secili_no)
        except Exception as hata:
            messagebox.showerror("Silinemedi", str(hata))
            return

        messagebox.showinfo("Bilgi", f"{ad} silindi.")
        self.temizle()
        self.ara()

    def temizle(self):
        self.secili_no = None
        for kutu in (self.isim, self.soyisim, self.telefon, self.eposta, self.ilce):
            kutu.delete(0, "end")
        self.il.set("")
        self.tablo.selection_remove(self.tablo.selection())

def secim_listesi(satirlar):
    """[(3, 'Mehmet Kaya'), ...] -> ['3 - Mehmet Kaya', ...]"""
    return [f"{no} - {ad}" for no, ad in satirlar]


def secimden_numara(metin):
    """'3 - Mehmet Kaya' -> 3"""
    return int(metin.split(" - ")[0])


def aramali_kutu_yap(kutu, tum_degerler):
    """Combobox'a yazılan metne göre listeyi süzer.
    Her kelime, Türkçe karakter ve büyük/küçük harf farkı gözetmeden aranır:
    'ahmet yil', 'AHMET', 'yilmaz' -> '1 - Ahmet Yılmaz'"""
    kutu.tum_degerler = tum_degerler
    kutu["values"] = tum_degerler

    def suz(olay):
        if olay.keysym in ("Up", "Down", "Return", "Escape"):
            return
        kelimeler = sadelestir(kutu.get()).split()
        kutu["values"] = [d for d in kutu.tum_degerler
                          if all(k in sadelestir(d) for k in kelimeler)]

    kutu.bind("<KeyRelease>", suz)


class SatisSekmesi(ttk.Frame):
    def __init__(self, ebeveyn, db):
        super().__init__(ebeveyn, padding=10)
        self.db = db

        # Yeni satış formu (en alt)
        form = ttk.LabelFrame(self, text="Yeni satış", padding=10)
        form.pack(side="bottom", fill="x", pady=(10, 0))

        ttk.Label(form, text="Müşteri:").grid(row=0, column=0, sticky="e", padx=5, pady=4)
        self.musteri = ttk.Combobox(form, width=30)
        self.musteri.grid(row=0, column=1, padx=5, pady=4)
        ttk.Label(form, text="Satış elemanı:").grid(row=0, column=2, sticky="e", padx=5, pady=4)
        self.personel = ttk.Combobox(form, width=25, state="readonly")
        self.personel.grid(row=0, column=3, padx=5, pady=4)

        ttk.Label(form, text="Saat:").grid(row=1, column=0, sticky="e", padx=5, pady=4)
        self.saat = ttk.Combobox(form, width=60)
        self.saat.grid(row=1, column=1, columnspan=3, sticky="w", padx=5, pady=4)

        ttk.Label(form, text="Adet:").grid(row=2, column=0, sticky="e", padx=5, pady=4)
        self.adet = ttk.Spinbox(form, from_=1, to=100, width=8)
        self.adet.set(1)
        self.adet.grid(row=2, column=1, sticky="w", padx=5, pady=4)
        ttk.Label(form, text="Ödeme türü:").grid(row=2, column=2, sticky="e", padx=5, pady=4)
        self.odeme = ttk.Combobox(form, width=25, state="readonly",
                                  values=("nakit", "kredi kartı", "havale"))
        self.odeme.set("nakit")
        self.odeme.grid(row=2, column=3, sticky="w", padx=5, pady=4)

        butonlar = ttk.Frame(form)
        butonlar.grid(row=3, column=0, columnspan=4, sticky="w", pady=(8, 0))
        ttk.Button(butonlar, text="Satışı Kaydet", command=self.satis_ekle).pack(side="left", padx=(0, 5))
        ttk.Button(butonlar, text="Formu Temizle", command=self.formu_temizle).pack(side="left", padx=5)
        ttk.Label(butonlar, text="(Müşteri ve saat kutusuna yazarak arayabilirsiniz)",
                  foreground="gray").pack(side="left", padx=10)

        # Seçili satışın detayları (formun üstü)
        detay = ttk.LabelFrame(self, text="Seçili satışın detayları", padding=10)
        detay.pack(side="bottom", fill="x")
        detay_sutunlari = ("Saat", "Adet", "Birim fiyat", "Tutar", "Garanti bitişi", "Garanti durumu")
        self.detay_tablo = ttk.Treeview(detay, columns=detay_sutunlari, show="headings", height=3)
        for sutun in detay_sutunlari:
            self.detay_tablo.heading(sutun, text=sutun)
        self.detay_tablo.pack(fill="x")

        # Satışlar tablosu (en üst, kalan alanı kullanır)
        ust = ttk.Frame(self)
        ust.pack(fill="x")
        ttk.Label(ust, text="Satışlar (bir satışa tıklayınca detayları aşağıda görünür)").pack(side="left")
        ttk.Button(ust, text="Seçili Satışı Sil", command=self.satis_sil).pack(side="right")
        tablo_cercevesi = ttk.Frame(self)
        tablo_cercevesi.pack(fill="both", expand=True, pady=(5, 10))
        sutunlar = ("No", "Tarih", "Müşteri", "Personel", "Ödeme türü", "Toplam tutar")
        self.tablo = ttk.Treeview(tablo_cercevesi, columns=sutunlar, show="headings")
        for sutun in sutunlar:
            self.tablo.heading(sutun, text=sutun)
        dikey = ttk.Scrollbar(tablo_cercevesi, orient="vertical", command=self.tablo.yview)
        self.tablo.configure(yscrollcommand=dikey.set)
        dikey.pack(side="right", fill="y")
        self.tablo.pack(side="left", fill="both", expand=True)
        self.tablo.bind("<<TreeviewSelect>>", self.satis_secildi)

        self.listele()
        self.secenekleri_yukle()

    def secenekleri_yukle(self):
        """Açılır listeleri veritabanından doldurur (stoklar değişince de çağrılır)."""
        aramali_kutu_yap(self.musteri, secim_listesi(self.db.musteri_listesi()))
        aramali_kutu_yap(self.saat, secim_listesi(self.db.saat_listesi()))
        self.personel["values"] = secim_listesi(self.db.satis_elemanlari())

    def listele(self):
        self.tablo.delete(*self.tablo.get_children())
        for satir in self.db.satislar():
            self.tablo.insert("", "end", values=satir)
        sutunlari_ayarla(self.tablo)
        self.detay_tablo.delete(*self.detay_tablo.get_children())
        sutunlari_ayarla(self.detay_tablo)

    def satis_secildi(self, olay):
        secim = self.tablo.selection()
        if not secim:
            return
        satis_no = int(self.tablo.item(secim[0], "values")[0])
        self.detay_tablo.delete(*self.detay_tablo.get_children())
        for satir in self.db.satis_detaylari(satis_no):
            self.detay_tablo.insert("", "end", values=satir)
        sutunlari_ayarla(self.detay_tablo)

    def satis_ekle(self):
        # Müşteri ve saat, listedeki seçeneklerden biri olmalı
        if self.musteri.get() not in self.musteri.tum_degerler:
            messagebox.showwarning("Uyarı", "Listeden bir müşteri seçin.")
            return
        if not self.personel.get():
            messagebox.showwarning("Uyarı", "Bir satış elemanı seçin.")
            return
        if self.saat.get() not in self.saat.tum_degerler:
            messagebox.showwarning("Uyarı", "Listeden bir saat seçin.")
            return
        try:
            adet = int(self.adet.get())
            if adet <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Uyarı", "Adet 1 veya daha büyük bir tam sayı olmalı.")
            return

        try:
            satis_no = self.db.satis_ekle(secimden_numara(self.musteri.get()),
                                          secimden_numara(self.personel.get()),
                                          self.odeme.get(),
                                          secimden_numara(self.saat.get()),
                                          adet)
        except Exception as hata:
            messagebox.showerror("Satış yapılamadı", str(hata))
            return

        messagebox.showinfo("Bilgi", f"{satis_no} numaralı satış kaydedildi.\n"
                                     "Stok düşüldü ve 2 yıllık garanti oluşturuldu.")
        self.formu_temizle()
        self.listele()
        self.secenekleri_yukle()     # stok değiştiği için saat listesini yenile

        # Yeni satışı seçip detaylarını göster
        for satir in self.tablo.get_children():
            if self.tablo.item(satir, "values")[0] == str(satis_no):
                self.tablo.selection_set(satir)

    def satis_sil(self):
        secim = self.tablo.selection()
        if not secim:
            messagebox.showwarning("Uyarı", "Önce tablodan bir satış seçin.")
            return
        satis_no, tarih, musteri = self.tablo.item(secim[0], "values")[:3]
        if not messagebox.askyesno("Onay", f"{satis_no} numaralı satış ({tarih}, {musteri}) "
                                            "ve detayları silinsin mi?"):
            return
        try:
            self.db.satis_sil(int(satis_no))
        except Exception as hata:
            messagebox.showerror("Silinemedi", str(hata))
            return

        messagebox.showinfo("Bilgi", f"{satis_no} numaralı satış silindi.")
        self.listele()
    
    def formu_temizle(self):
        self.musteri.set("")
        self.musteri["values"] = self.musteri.tum_degerler
        self.saat.set("")
        self.saat["values"] = self.saat.tum_degerler
        self.personel.set("")
        self.odeme.set("nakit")
        self.adet.set(1)


class TamirSekmesi(ttk.Frame):
    def __init__(self, ebeveyn, db):
        super().__init__(ebeveyn, padding=10)
        self.db = db

        # Durum güncelleme (en alt)
        form = ttk.LabelFrame(self, text="Seçili tamirin durumunu güncelle", padding=10)
        form.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Label(form, text="Yeni durum:").pack(side="left")
        self.durum = ttk.Combobox(form, width=18, state="readonly",
                                  values=("bekliyor", "tamirde", "teslim edildi"))
        self.durum.pack(side="left", padx=5)
        ttk.Button(form, text="Durumu Güncelle", command=self.durum_guncelle).pack(side="left", padx=5)
        ttk.Label(form, text="('teslim edildi' seçilince teslim tarihi otomatik olarak bugün olur)",
                  foreground="gray").pack(side="left", padx=10)

        # Tamir kayıtları tablosu
        ttk.Label(self, text="Tamir kayıtları (toplam ücret = işçilik + kullanılan parçalar)").pack(anchor="w")
        tablo_cercevesi = ttk.Frame(self)
        tablo_cercevesi.pack(fill="both", expand=True, pady=(5, 0))
        sutunlar = ("No", "Getirilme", "Müşteri", "Saat", "Arıza", "Durum",
                    "Teslim", "İşçilik", "Toplam ücret")
        self.tablo = ttk.Treeview(tablo_cercevesi, columns=sutunlar, show="headings")
        for sutun in sutunlar:
            self.tablo.heading(sutun, text=sutun)
        yatay = ttk.Scrollbar(tablo_cercevesi, orient="horizontal", command=self.tablo.xview)
        dikey = ttk.Scrollbar(tablo_cercevesi, orient="vertical", command=self.tablo.yview)
        self.tablo.configure(xscrollcommand=yatay.set, yscrollcommand=dikey.set)
        yatay.pack(side="bottom", fill="x")
        dikey.pack(side="right", fill="y")
        self.tablo.pack(side="left", fill="both", expand=True)
        self.tablo.bind("<<TreeviewSelect>>", self.tamir_secildi)

        self.listele()

    def listele(self):
        self.tablo.delete(*self.tablo.get_children())
        for satir in self.db.tamirler():
            self.tablo.insert("", "end", values=satir)
        sutunlari_ayarla(self.tablo)

    def tamir_secildi(self, olay):
        """Seçilen tamirin şu anki durumunu kutuya yazar."""
        secim = self.tablo.selection()
        if secim:
            self.durum.set(self.tablo.item(secim[0], "values")[5])

    def durum_guncelle(self):
        secim = self.tablo.selection()
        if not secim:
            messagebox.showwarning("Uyarı", "Önce tablodan bir tamir kaydı seçin.")
            return
        tamir_no = int(self.tablo.item(secim[0], "values")[0])
        try:
            self.db.tamir_durumu_guncelle(tamir_no, self.durum.get())
        except Exception as hata:
            messagebox.showerror("Hata", f"Durum güncellenemedi:\n{hata}")
            return

        messagebox.showinfo("Bilgi", f"{tamir_no} numaralı tamirin durumu '{self.durum.get()}' yapıldı.")
        self.listele()
        for satir in self.tablo.get_children():
            if self.tablo.item(satir, "values")[0] == str(tamir_no):
                self.tablo.selection_set(satir)

 
def main():
    gecici = tk.Tk()
    gecici.withdraw()

    while True:
        sifre = simpledialog.askstring("Veritabanı bağlantısı", "PostgreSQL şifresi:",
                                       show="*", parent=gecici)
        if sifre is None:          # Kullanıcı "Cancel"a bastı
            gecici.destroy()
            return
        try:
            db = Veritabani(sifre)
            break                  # Bağlantı kuruldu, döngüden çık
        except Exception:
            messagebox.showerror("Bağlantı hatası",
                                 "Şifre yanlış ya da veritabanına ulaşılamadı.\nTekrar deneyin.",
                                 parent=gecici)

    gecici.destroy()

    uygulama = SaatciUygulamasi(db)
    uygulama.mainloop()

if __name__ == "__main__":
    main()