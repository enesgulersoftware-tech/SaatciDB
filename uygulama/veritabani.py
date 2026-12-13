from difflib import SequenceMatcher
import psycopg2

from sehirler import sadelestir


class Veritabani:
    def __init__(self, sifre):
        self.baglanti = psycopg2.connect(
            host="localhost",
            port=5432,
            dbname="SaatciDB",
            user="postgres",
            password=sifre
        )

    def kapat(self):
        self.baglanti.close()


    # İsim ve soyisim birleştirilip sadeleştirilir: küçük harf, Türkçe karakter yok, boşluk yok.
    SADE_AD = """REPLACE(LOWER(TRANSLATE(k."isim" || k."soyIsim",
                 'ÇĞİIÖŞÜçğıöşü', 'cgiiosucgiosu')), ' ', '')"""

    MUSTERI_SORGUSU = """
        SELECT k."kisiNumarasi", k."isim", k."soyIsim", k."telefonNumarasi",
               COALESCE(m."ePosta", ''), ic."adi" || ' / ' || il."adi",
               TO_CHAR(m."kayitTarihi", 'DD.MM.YYYY')
        FROM "Kisi" k
        JOIN "Musteri" m ON k."kisiNumarasi" = m."kisiNumarasi"
        JOIN "Ilce" ic   ON k."ikametgah" = ic."ilceNumarasi"
        JOIN "Il" il     ON ic."ilPlakaKodu" = il."plakaKodu"
    """

    def musteri_ara(self, metin):
        """Yazılan her kelime, müşterinin sadeleştirilmiş adında geçmelidir.
        'yusuf dogan', 'YUSUFEFEDOGAN', 'doğan yusuf' -> Yusuf Efe Doğan"""
        kelimeler = sadelestir(metin).split()
        sql = self.MUSTERI_SORGUSU + " WHERE TRUE"
        parametreler = []
        for kelime in kelimeler:
            sql += " AND " + self.SADE_AD + " LIKE %s"
            parametreler.append("%" + kelime + "%")
        sql += ' ORDER BY k."kisiNumarasi"'

        imlec = self.baglanti.cursor()
        imlec.execute(sql, parametreler)
        satirlar = imlec.fetchall()
        imlec.close()
        return satirlar

    def musteri_benzer_ara(self, metin, esik=0.7):
        """Tam eşleşme yoksa yazım hatalarına karşı benzer isimleri bulur.
        'ahmt yılmz' -> Ahmet Yılmaz"""
        aranan = sadelestir(metin).split()
        if not aranan:
            return []
        sonuclar = []
        for satir in self.musteri_ara(""):
            ad_kelimeleri = sadelestir(satir[1] + " " + satir[2]).split()
            # Bitişik yazım için: tüm ad ile tüm aranan metin
            puan = SequenceMatcher(None, "".join(aranan), "".join(ad_kelimeleri)).ratio()
            # Kelime kelime: her aranan kelime için addaki en benzer kelime
            kelime_puani = sum(max(SequenceMatcher(None, a, k).ratio() for k in ad_kelimeleri)
                               for a in aranan) / len(aranan)
            puan = max(puan, kelime_puani)
            if puan >= esik:
                sonuclar.append((puan, satir))
        sonuclar.sort(key=lambda x: x[0], reverse=True)
        return [satir for puan, satir in sonuclar]

    def _ilce_numarasi(self, imlec, plaka, il_adi, ilce_adi):
        """İl yoksa ekler. İlçe o ilde varsa numarasını, yoksa ekleyip yeni numarasını döndürür."""
        imlec.execute("""
            INSERT INTO "Il" ("plakaKodu", "adi") VALUES (%s, %s)
            ON CONFLICT ("plakaKodu") DO NOTHING
        """, (plaka, il_adi))

        imlec.execute("""
            SELECT "ilceNumarasi", "adi" FROM "Ilce" WHERE "ilPlakaKodu" = %s
        """, (plaka,))
        for numara, ad in imlec.fetchall():
            if sadelestir(ad) == sadelestir(ilce_adi):
                return numara

        imlec.execute("""
            INSERT INTO "Ilce" ("ilPlakaKodu", "adi") VALUES (%s, %s)
            RETURNING "ilceNumarasi"
        """, (plaka, ilce_adi))
        return imlec.fetchone()[0]

    def musteri_ekle(self, isim, soyisim, telefon, eposta, plaka, il_adi, ilce_adi):
        imlec = self.baglanti.cursor()
        try:
            ilce_no = self._ilce_numarasi(imlec, plaka, il_adi, ilce_adi)

            # Kalıtım: önce üst tip (Kisi), sonra aynı numarayla alt tip (Musteri)
            imlec.execute("""
                INSERT INTO "Kisi" ("isim", "soyIsim", "telefonNumarasi", "ikametgah")
                VALUES (%s, %s, %s, %s)
                RETURNING "kisiNumarasi"
            """, (isim, soyisim, telefon, ilce_no))
            kisi_no = imlec.fetchone()[0]
            imlec.execute("""
                INSERT INTO "Musteri" ("kisiNumarasi", "ePosta") VALUES (%s, %s)
            """, (kisi_no, eposta or None))

            self.baglanti.commit()
            return kisi_no
        except Exception:
            self.baglanti.rollback()
            raise
        finally:
            imlec.close()

    def musteri_guncelle(self, kisi_no, isim, soyisim, telefon, eposta, plaka, il_adi, ilce_adi):
        imlec = self.baglanti.cursor()
        try:
            ilce_no = self._ilce_numarasi(imlec, plaka, il_adi, ilce_adi)

            # Ortak bilgiler üst tipte (Kisi), e-posta alt tipte (Musteri)
            imlec.execute("""
                UPDATE "Kisi"
                SET "isim" = %s, "soyIsim" = %s, "telefonNumarasi" = %s, "ikametgah" = %s
                WHERE "kisiNumarasi" = %s
            """, (isim, soyisim, telefon, ilce_no, kisi_no))
            imlec.execute("""
                UPDATE "Musteri" SET "ePosta" = %s WHERE "kisiNumarasi" = %s
            """, (eposta or None, kisi_no))

            self.baglanti.commit()
        except Exception:
            self.baglanti.rollback()
            raise
        finally:
            imlec.close()

    def musteri_sil(self, kisi_no):
        """Kişi aynı zamanda personelse sadece müşteri kaydı silinir (örtüşme).
        Değilse Kisi kaydı silinir, Musteri kaydı ON DELETE CASCADE ile gider.
        Satışı veya tamiri olan müşteri silinemez (FK hatası)."""
        imlec = self.baglanti.cursor()
        try:
            imlec.execute('SELECT 1 FROM "Personel" WHERE "kisiNumarasi" = %s', (kisi_no,))
            personel_mi = imlec.fetchone() is not None

            if personel_mi:
                imlec.execute('DELETE FROM "Musteri" WHERE "kisiNumarasi" = %s', (kisi_no,))
            else:
                imlec.execute('DELETE FROM "Kisi" WHERE "kisiNumarasi" = %s', (kisi_no,))

            self.baglanti.commit()
        except psycopg2.errors.ForeignKeyViolation:
            self.baglanti.rollback()
            raise ValueError("Bu müşterinin satış veya tamir kaydı olduğu için silinemez.")
        except Exception:
            self.baglanti.rollback()
            raise
        finally:
            imlec.close()

    def markalar(self):
        imlec = self.baglanti.cursor()
        imlec.execute('SELECT "markaAdi" FROM "Marka" ORDER BY "markaAdi"')
        satirlar = [satir[0] for satir in imlec.fetchall()]
        imlec.close()
        return satirlar

    def markalari_esle(self, metin):
        """Yazılan marka adını veritabanındaki markalarla eşleştirir.
        Döndürdüğü: (eşleşen marka adları, benzerlikle mi bulundu)
        'CASİO', 'casio', 'cas' -> Casio  |  'kasio', 'aple' -> benzerlikle Casio, Apple"""
        aranan = sadelestir(metin).replace(" ", "")
        markalar = self.markalar()

        # 1) Yazılan metin marka adının içinde geçiyor mu?
        eslesenler = [m for m in markalar if aranan in sadelestir(m).replace(" ", "")]
        if eslesenler:
            return eslesenler, False

        # 2) Geçmiyorsa yazım hatası olabilir: benzerlik puanına bak
        benzerler = [m for m in markalar
                        if SequenceMatcher(None, aranan, sadelestir(m).replace(" ", "")).ratio() >= 0.7]
        return benzerler, True
    
    def stoktaki_saatler(self, marka, en_dusuk, en_yuksek):
        """Fonksiyon 4: stoktakiSaatleriListele. Boş bırakılan filtre için None gönderilir."""
        imlec = self.baglanti.cursor()
        imlec.execute('SELECT * FROM "stoktakiSaatleriListele"(%s, %s, %s)',
                      (marka, en_dusuk, en_yuksek))
        satirlar = imlec.fetchall()
        imlec.close()
        return satirlar

    def satislar(self):
        imlec = self.baglanti.cursor()
        imlec.execute("""
            SELECT s."satisNumarasi", TO_CHAR(s."satisTarihi", 'DD.MM.YYYY'),
                    km."isim" || ' ' || km."soyIsim",
                    kp."isim" || ' ' || kp."soyIsim",
                    s."odemeTuru", s."toplamTutar"
            FROM "Satis" s
            JOIN "Kisi" km ON s."musteriNumarasi"  = km."kisiNumarasi"
            JOIN "Kisi" kp ON s."personelNumarasi" = kp."kisiNumarasi"
            ORDER BY s."satisNumarasi" DESC
        """)
        satirlar = imlec.fetchall()
        imlec.close()
        return satirlar

    def satis_detaylari(self, satis_no):
        """Fonksiyon 3: garantiDevamEdiyorMu her satış detayı için çağrılır."""
        imlec = self.baglanti.cursor()
        imlec.execute("""
            SELECT m."markaAdi" || ' ' || sa."model", d."satilanAdet", d."birimFiyat",
                   d."satilanAdet" * d."birimFiyat",
                   TO_CHAR(g."bitisTarihi", 'DD.MM.YYYY'),
                   CASE WHEN "garantiDevamEdiyorMu"(d."garantiNumarasi")
                        THEN 'Devam ediyor' ELSE 'Bitti' END
            FROM "SatisDetayi" d
            JOIN "Saat" sa   ON d."saatNumarasi" = sa."saatNumarasi"
            JOIN "Marka" m   ON sa."markaNumarasi" = m."markaNumarasi"
            JOIN "Garanti" g ON d."garantiNumarasi" = g."garantiNumarasi"
            WHERE d."satisNumarasi" = %s
        """, (satis_no,))
        satirlar = imlec.fetchall()
        imlec.close()
        return satirlar

    def musteri_listesi(self):
        imlec = self.baglanti.cursor()
        imlec.execute("""
            SELECT k."kisiNumarasi", k."isim" || ' ' || k."soyIsim"
            FROM "Kisi" k
            JOIN "Musteri" m ON k."kisiNumarasi" = m."kisiNumarasi"
            ORDER BY k."isim", k."soyIsim"
        """)
        satirlar = imlec.fetchall()
        imlec.close()
        return satirlar

    def satis_elemanlari(self):
        imlec = self.baglanti.cursor()
        imlec.execute("""
            SELECT k."kisiNumarasi", k."isim" || ' ' || k."soyIsim"
            FROM "Kisi" k
            JOIN "Personel" p ON k."kisiNumarasi" = p."kisiNumarasi"
            WHERE p."gorev" = 'satış elemanı'
            ORDER BY k."isim"
        """)
        satirlar = imlec.fetchall()
        imlec.close()
        return satirlar

    def saat_listesi(self):
        imlec = self.baglanti.cursor()
        imlec.execute("""
            SELECT s."saatNumarasi",
                   m."markaAdi" || ' ' || s."model" || ' - ' || s."fiyat" || ' TL (stok: '
                   || s."stokMiktari" || ')'
            FROM "Saat" s
            JOIN "Marka" m ON s."markaNumarasi" = m."markaNumarasi"
            ORDER BY m."markaAdi", s."model"
        """)
        satirlar = imlec.fetchall()
        imlec.close()
        return satirlar

    def satis_ekle(self, musteri_no, personel_no, odeme_turu, saat_no, adet):
        """Tek bir işlem (transaction) içinde:
        1) Garanti oluşturulur (bugünden itibaren 2 yıl)
        2) Satış oluşturulur
        3) Satış detayı eklenir -> stokKontrolTR ve satisStokAzaltTR tetikleyicileri çalışır
        4) Toplam tutar Fonksiyon 2 (satisToplamTutari) ile hesaplanır
        Bir adımda hata olursa (örneğin yetersiz stok) hiçbiri kaydedilmez."""
        imlec = self.baglanti.cursor()
        try:
            imlec.execute("""
                INSERT INTO "Garanti" ("baslangicTarihi", "bitisTarihi")
                VALUES (CURRENT_DATE, CURRENT_DATE + INTERVAL '2 years')
                RETURNING "garantiNumarasi"
            """)
            garanti_no = imlec.fetchone()[0]

            imlec.execute("""
                INSERT INTO "Satis" ("odemeTuru", "musteriNumarasi", "personelNumarasi")
                VALUES (%s, %s, %s)
                RETURNING "satisNumarasi"
            """, (odeme_turu, musteri_no, personel_no))
            satis_no = imlec.fetchone()[0]

            # Birim fiyat, saatin o anki fiyatından alınır
            imlec.execute("""
                INSERT INTO "SatisDetayi"
                    ("satisNumarasi", "saatNumarasi", "satilanAdet", "garantiNumarasi", "birimFiyat")
                SELECT %s, %s, %s, %s, "fiyat" FROM "Saat" WHERE "saatNumarasi" = %s
            """, (satis_no, saat_no, adet, garanti_no, saat_no))

            imlec.execute("""
                UPDATE "Satis" SET "toplamTutar" = "satisToplamTutari"(%s)
                WHERE "satisNumarasi" = %s
            """, (satis_no, satis_no))

            self.baglanti.commit()
            return satis_no
        except psycopg2.Error as hata:
            self.baglanti.rollback()
            # Tetikleyicinin mesajını (örneğin "Yetersiz stok: ...") kullanıcıya ilet
            raise ValueError(hata.diag.message_primary or str(hata))
        finally:
            imlec.close()

    def satis_sil(self, satis_no):
        """Satış silinince detayları ON DELETE CASCADE ile kendiliğinden silinir.
        Detaylara bağlı garanti kayıtları boşta kalmasın diye onlar da silinir."""
        imlec = self.baglanti.cursor()
        try:
            imlec.execute('SELECT "garantiNumarasi" FROM "SatisDetayi" WHERE "satisNumarasi" = %s',
                            (satis_no,))
            garantiler = [satir[0] for satir in imlec.fetchall()]

            imlec.execute('DELETE FROM "Satis" WHERE "satisNumarasi" = %s', (satis_no,))
            if garantiler:
                imlec.execute('DELETE FROM "Garanti" WHERE "garantiNumarasi" = ANY(%s)',
                                (garantiler,))

            self.baglanti.commit()
        except Exception:
            self.baglanti.rollback()
            raise
        finally:
            imlec.close()

    def tamirler(self):
        """Fonksiyon 1: tamirToplamUcreti her tamir kaydı için çağrılır."""
        imlec = self.baglanti.cursor()
        imlec.execute("""
            SELECT t."tamirNumarasi", TO_CHAR(t."getirilmeTarihi", 'DD.MM.YYYY'),
                    k."isim" || ' ' || k."soyIsim",
                    t."saatMarka" || COALESCE(' ' || t."saatModel", ''),
                    t."arizaAciklamasi", t."durumu",
                    COALESCE(TO_CHAR(t."teslimTarihi", 'DD.MM.YYYY'), '-'),
                    t."iscilikUcreti", "tamirToplamUcreti"(t."tamirNumarasi")
            FROM "TamirKaydi" t
            JOIN "Kisi" k ON t."musteriNumarasi" = k."kisiNumarasi"
            ORDER BY t."tamirNumarasi" DESC
        """)
        satirlar = imlec.fetchall()
        imlec.close()
        return satirlar

    def tamir_durumu_guncelle(self, tamir_no, yeni_durum):
        """'teslim edildi' seçilirse teslimTarihiTR tetikleyicisi teslim tarihini bugün yapar."""
        imlec = self.baglanti.cursor()
        try:
            imlec.execute('UPDATE "TamirKaydi" SET "durumu" = %s WHERE "tamirNumarasi" = %s',
                          (yeni_durum, tamir_no))
            self.baglanti.commit()
        except Exception:
            self.baglanti.rollback()
            raise
        finally:
            imlec.close()








    
    