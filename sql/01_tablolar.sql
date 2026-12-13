DROP TABLE IF EXISTS "TamirParca", "TamirKaydi", "YedekParca",
    "SatisDetayi", "Satis", "Garanti",
    "FiyatGecmisi", "KolSaati", "DuvarSaati", "AkilliSaat", "Saat",
    "Tedarikci", "Marka", "Personel", "Musteri", "Kisi", "Ilce", "Il" CASCADE; -- Bir tabloyu silerken başka tablolar FK ile ona bağlıysa PostgreSQL silmeye izin vermez ve hata verir. DROP TABLE ... CASCADE yazarsak tablo silinir ve ona bağlı FK kısıtları da otomatik olarak kaldırılır. Diğer tabloların kendisi ve verileri silinmez.



-- ---------- ADRES ----------

CREATE TABLE "Il" (
    "plakaKodu"  SMALLINT,
    "adi"        VARCHAR(30) NOT NULL,
    CONSTRAINT "IlPK" PRIMARY KEY ("plakaKodu"),
    CONSTRAINT "plakaKoduCHK" CHECK ("plakaKodu" BETWEEN 1 AND 81)
);

CREATE TABLE "Ilce" (
    "ilceNumarasi"  SERIAL,
    "ilPlakaKodu"   SMALLINT NOT NULL,
    "adi"           VARCHAR(50) NOT NULL,
    CONSTRAINT "IlcePK" PRIMARY KEY ("ilceNumarasi"),
    CONSTRAINT "IlceIlFK" FOREIGN KEY ("ilPlakaKodu") REFERENCES "Il" ("plakaKodu")
);


-- ---------- KISILER ---------- 

CREATE TABLE "Kisi" (
    "kisiNumarasi"     SERIAL,
    "isim"             VARCHAR(50) NOT NULL,
    "soyIsim"          VARCHAR(50) NOT NULL,
    "telefonNumarasi"  VARCHAR(15) NOT NULL,
    "ikametgah"        INTEGER NOT NULL,
    CONSTRAINT "KisiPK" PRIMARY KEY ("kisiNumarasi"),
    CONSTRAINT "KisiIlceFK" FOREIGN KEY ("ikametgah") REFERENCES "Ilce" ("ilceNumarasi")
);


CREATE TABLE "Musteri" (
    "kisiNumarasi"  INTEGER,
    "ePosta"        VARCHAR(100),
    "kayitTarihi"   DATE NOT NULL DEFAULT CURRENT_DATE,
    CONSTRAINT "MusteriPK" PRIMARY KEY ("kisiNumarasi"),
    CONSTRAINT "MusteriKisiFK" FOREIGN KEY ("kisiNumarasi")
        REFERENCES "Kisi" ("kisiNumarasi") ON DELETE CASCADE 
);

CREATE TABLE "Personel" (
    "kisiNumarasi"      INTEGER,
    "maas"              NUMERIC(10,2) NOT NULL,
    "iseBaslamaTarihi"  DATE NOT NULL,
    "gorev"             VARCHAR(20) NOT NULL,
    CONSTRAINT "PersonelPK" PRIMARY KEY ("kisiNumarasi"),
    CONSTRAINT "PersonelKisiFK" FOREIGN KEY ("kisiNumarasi")
        REFERENCES "Kisi" ("kisiNumarasi") ON DELETE CASCADE,
    CONSTRAINT "maasCHK" CHECK ("maas" > 0),
    CONSTRAINT "gorevCHK" CHECK ("gorev" IN ('satış elemanı', 'tamirci'))
);


-- ---------- SAATLER ----------

CREATE TABLE "Marka" (
    "markaNumarasi"  SERIAL,
    "markaAdi"       VARCHAR(50) NOT NULL,
    CONSTRAINT "MarkaPK" PRIMARY KEY ("markaNumarasi")
);

CREATE TABLE "Tedarikci" (
    "tedarikciNumarasi"  SERIAL,
    "firmaAdi"           VARCHAR(100) NOT NULL,
    "telefonNumarasi"    VARCHAR(15) NOT NULL,
    CONSTRAINT "TedarikciPK" PRIMARY KEY ("tedarikciNumarasi")
);

CREATE TABLE "Saat" (
    "saatNumarasi"       SERIAL,
    "model"              VARCHAR(50) NOT NULL,
    "fiyat"              NUMERIC(10,2) NOT NULL,
    "stokMiktari"        INTEGER NOT NULL DEFAULT 0,
    "markaNumarasi"      INTEGER NOT NULL,
    "tedarikciNumarasi"  INTEGER NOT NULL,
    CONSTRAINT "SaatPK" PRIMARY KEY ("saatNumarasi"),
    CONSTRAINT "SaatMarkaFK" FOREIGN KEY ("markaNumarasi") REFERENCES "Marka" ("markaNumarasi"),
    CONSTRAINT "SaatTedarikciFK" FOREIGN KEY ("tedarikciNumarasi") REFERENCES "Tedarikci" ("tedarikciNumarasi"),
    CONSTRAINT "saatFiyatCHK" CHECK ("fiyat" > 0),
    CONSTRAINT "saatStokCHK" CHECK ("stokMiktari" >= 0)
);

CREATE TABLE "KolSaati" (
    "saatNumarasi"           INTEGER,
    "mekanizmaTuru"          VARCHAR(30) NOT NULL,
    "suGecirmezlikDerecesi"  VARCHAR(20) NOT NULL,
    "kayisTipi"              VARCHAR(30) NOT NULL,
    CONSTRAINT "KolSaatiPK" PRIMARY KEY ("saatNumarasi"),
    CONSTRAINT "KolSaatiSaatFK" FOREIGN KEY ("saatNumarasi")
        REFERENCES "Saat" ("saatNumarasi") ON DELETE CASCADE
);

CREATE TABLE "DuvarSaati" (
    "saatNumarasi"  INTEGER,
    "pilTuru"       VARCHAR(20) NOT NULL,
    "pilAdeti"      SMALLINT NOT NULL,
    CONSTRAINT "DuvarSaatiPK" PRIMARY KEY ("saatNumarasi"),
    CONSTRAINT "DuvarSaatiSaatFK" FOREIGN KEY ("saatNumarasi")
        REFERENCES "Saat" ("saatNumarasi") ON DELETE CASCADE,
    CONSTRAINT "pilAdetiCHK" CHECK ("pilAdeti" > 0)
);

CREATE TABLE "AkilliSaat" (
    "saatNumarasi"           INTEGER,
    "pilOmru"                INTEGER NOT NULL,
    "suGecirmezlikDerecesi"  VARCHAR(20) NOT NULL,
    "kayisTipi"              VARCHAR(30) NOT NULL,
    CONSTRAINT "AkilliSaatPK" PRIMARY KEY ("saatNumarasi"),
    CONSTRAINT "AkilliSaatSaatFK" FOREIGN KEY ("saatNumarasi")
        REFERENCES "Saat" ("saatNumarasi") ON DELETE CASCADE
);

CREATE TABLE "FiyatGecmisi" (
    "gecmisNumarasi"    SERIAL,
    "saatNumarasi"      INTEGER NOT NULL,
    "yeniFiyat"         NUMERIC(10,2) NOT NULL,
    "eskiFiyat"         NUMERIC(10,2) NOT NULL,
    "degisiklikTarihi"  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT "FiyatGecmisiPK" PRIMARY KEY ("gecmisNumarasi"),
    CONSTRAINT "FiyatGecmisiSaatFK" FOREIGN KEY ("saatNumarasi")
        REFERENCES "Saat" ("saatNumarasi") ON DELETE CASCADE
);


-- ---------- SATIS VE GARANTI ----------

CREATE TABLE "Garanti" (
    "garantiNumarasi"  SERIAL,
    "baslangicTarihi"  DATE NOT NULL,
    "bitisTarihi"      DATE NOT NULL,
    CONSTRAINT "GarantiPK" PRIMARY KEY ("garantiNumarasi"),
    CONSTRAINT "garantiTarihCHK" CHECK ("bitisTarihi" > "baslangicTarihi")
);

CREATE TABLE "Satis" (
    "satisNumarasi"     SERIAL,
    "satisTarihi"       DATE NOT NULL DEFAULT CURRENT_DATE,
    "odemeTuru"         VARCHAR(20) NOT NULL,
    "toplamTutar"       NUMERIC(10,2) NOT NULL DEFAULT 0,
    "musteriNumarasi"   INTEGER NOT NULL,
    "personelNumarasi"  INTEGER NOT NULL,
    CONSTRAINT "SatisPK" PRIMARY KEY ("satisNumarasi"),
    CONSTRAINT "SatisMusteriFK" FOREIGN KEY ("musteriNumarasi") REFERENCES "Musteri" ("kisiNumarasi"),
    CONSTRAINT "SatisPersonelFK" FOREIGN KEY ("personelNumarasi") REFERENCES "Personel" ("kisiNumarasi")
);


CREATE TABLE "SatisDetayi" (
    "satisNumarasi"    INTEGER,
    "saatNumarasi"     INTEGER,
    "satilanAdet"      INTEGER NOT NULL,
    "garantiNumarasi"  INTEGER NOT NULL,
    "birimFiyat"       NUMERIC(10,2) NOT NULL,
    CONSTRAINT "SatisDetayiPK" PRIMARY KEY ("satisNumarasi", "saatNumarasi"),
    CONSTRAINT "SatisDetayiSatisFK" FOREIGN KEY ("satisNumarasi")
        REFERENCES "Satis" ("satisNumarasi") ON DELETE CASCADE,
    CONSTRAINT "SatisDetayiSaatFK" FOREIGN KEY ("saatNumarasi") REFERENCES "Saat" ("saatNumarasi"),
    CONSTRAINT "SatisDetayiGarantiFK" FOREIGN KEY ("garantiNumarasi") REFERENCES "Garanti" ("garantiNumarasi"),
    CONSTRAINT "garantiNumarasiUNQ" UNIQUE ("garantiNumarasi"),
    CONSTRAINT "satilanAdetCHK" CHECK ("satilanAdet" > 0),
    CONSTRAINT "birimFiyatCHK" CHECK ("birimFiyat" > 0)
);


-- ---------- TAMIR ----------

CREATE TABLE "YedekParca" (
    "parcaNumarasi"  SERIAL,
    "adi"            VARCHAR(50) NOT NULL,
    "fiyati"         NUMERIC(10,2) NOT NULL,
    "stokMiktari"    INTEGER NOT NULL DEFAULT 0,
    CONSTRAINT "YedekParcaPK" PRIMARY KEY ("parcaNumarasi"),
    CONSTRAINT "parcaFiyatCHK" CHECK ("fiyati" > 0),
    CONSTRAINT "parcaStokCHK" CHECK ("stokMiktari" >= 0)
);

CREATE TABLE "TamirKaydi" (
    "tamirNumarasi"     SERIAL,
    "getirilmeTarihi"   DATE NOT NULL DEFAULT CURRENT_DATE,
    "arizaAciklamasi"   TEXT NOT NULL,
    "iscilikUcreti"     NUMERIC(10,2) NOT NULL DEFAULT 0,
    "durumu"            VARCHAR(20) NOT NULL DEFAULT 'bekliyor',
    "teslimTarihi"      DATE,
    "saatMarka"         VARCHAR(50) NOT NULL,
    "saatModel"         VARCHAR(50),
    "musteriNumarasi"   INTEGER NOT NULL,
    "personelNumarasi"  INTEGER NOT NULL,
    CONSTRAINT "TamirKaydiPK" PRIMARY KEY ("tamirNumarasi"),
    CONSTRAINT "TamirMusteriFK" FOREIGN KEY ("musteriNumarasi") REFERENCES "Musteri" ("kisiNumarasi"),
    CONSTRAINT "TamirPersonelFK" FOREIGN KEY ("personelNumarasi") REFERENCES "Personel" ("kisiNumarasi"),
    CONSTRAINT "iscilikCHK" CHECK ("iscilikUcreti" >= 0),
    CONSTRAINT "durumuCHK" CHECK ("durumu" IN ('bekliyor', 'tamirde', 'teslim edildi'))
);

-- Ara tablo (TamirKaydi - YedekParca coka-cok). Bilesik PK.
CREATE TABLE "TamirParca" (
    "parcaNumarasi"   INTEGER,
    "tamirNumarasi"   INTEGER,
    "kullanilanAdet"  INTEGER NOT NULL,
    CONSTRAINT "TamirParcaPK" PRIMARY KEY ("parcaNumarasi", "tamirNumarasi"),
    CONSTRAINT "TamirParcaParcaFK" FOREIGN KEY ("parcaNumarasi") REFERENCES "YedekParca" ("parcaNumarasi"),
    CONSTRAINT "TamirParcaTamirFK" FOREIGN KEY ("tamirNumarasi")
        REFERENCES "TamirKaydi" ("tamirNumarasi") ON DELETE CASCADE,
    CONSTRAINT "kullanilanAdetCHK" CHECK ("kullanilanAdet" > 0)
);
