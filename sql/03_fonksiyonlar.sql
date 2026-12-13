-- Çalıştırma sırası: 01_tablolar.sql -> 02_veriler.sql -> 03_fonksiyonlar.sql -> 04_tetikleyiciler.sql
-- Bu dosya tekrar tekrar çalıştırılabilir: her fonksiyon önce silinip yeniden oluşturulur.



-- ---------------------------------------------------------------------
-- 1) tamirToplamUcreti
-- İş kuralı: Bir tamirin toplam ücreti, işçilik ücreti ile kullanılan
-- parçaların toplamıdır.
-- Parça kullanılmamış tamirlerde parça toplamı 0 kabul edilir.
-- Örnek: SELECT "tamirToplamUcreti"(2);
-- ---------------------------------------------------------------------
DROP FUNCTION IF EXISTS "tamirToplamUcreti"(INTEGER);

CREATE FUNCTION "tamirToplamUcreti"(tamirNo INTEGER)
RETURNS NUMERIC -- Para hesabı olduğu için daha hassas bir veri türü olan NUMERIC veri türünü seçtik
AS $$
DECLARE
    iscilik     NUMERIC;
    parcaToplam NUMERIC;
BEGIN
    SELECT "iscilikUcreti" INTO iscilik --iscilik değişkenine değer atadık burada
    FROM "TamirKaydi"
    WHERE "tamirNumarasi" = tamirNo;

    IF NOT FOUND THEN
        RAISE EXCEPTION '% numaralı tamir kaydı bulunamadı.', tamirNo;
    END IF;

    SELECT COALESCE(SUM(tp."kullanilanAdet" * yp."fiyati"), 0) INTO parcaToplam --Burada SUM fonksiyonu ile çarpımlar toplanır. Eğer ki null ise 0 değeri geri döndürür
    FROM "TamirParca" tp
    JOIN "YedekParca" yp ON tp."parcaNumarasi" = yp."parcaNumarasi"
    WHERE tp."tamirNumarasi" = tamirNo;

    RETURN iscilik + parcaToplam;
END;
$$ LANGUAGE plpgsql;


-- ---------------------------------------------------------------------
-- 2) satisToplamTutari
-- İş kuralı: Bir satışın toplam tutarı, satış detaylarındaki tutarların
-- (satılan adet x birim fiyat) toplamıdır.
-- Uygulama, satışa detay ekledikten sonra Satis.toplamTutar sütununu
-- bu fonksiyonla günceller:
--   UPDATE "Satis" SET "toplamTutar" = "satisToplamTutari"(6) WHERE "satisNumarasi" = 6;
-- Örnek: SELECT "satisToplamTutari"(2);
-- ---------------------------------------------------------------------
DROP FUNCTION IF EXISTS "satisToplamTutari"(INTEGER);

CREATE FUNCTION "satisToplamTutari"(satisNo INTEGER)
RETURNS NUMERIC
AS $$
DECLARE
    toplam NUMERIC;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM "Satis" WHERE "satisNumarasi" = satisNo) THEN -- SELECT 1 sadece varlığını kontrol ediyorum demenin yaygın yoludur. İstersek SELECT * de yapabilirdik
        RAISE EXCEPTION '% numaralı satış bulunamadı.', satisNo;
    END IF;

    SELECT COALESCE(SUM("satilanAdet" * "birimFiyat"), 0) INTO toplam
    FROM "SatisDetayi"
    WHERE "satisNumarasi" = satisNo;

    RETURN toplam;
END;
$$ LANGUAGE plpgsql;


-- ---------------------------------------------------------------------
-- 3) garantiDevamEdiyorMu
-- İş kuralı: Bir saatin garantisinin devam edip etmediği sorgulanabilir.
-- Bugünün tarihi garantinin başlangıç ve bitiş tarihleri arasındaysa
-- TRUE, değilse FALSE döndürür.
-- Örnek: SELECT "garantiDevamEdiyorMu"(1);   -- süresi dolmuş: false
-- ---------------------------------------------------------------------
DROP FUNCTION IF EXISTS "garantiDevamEdiyorMu"(INTEGER);

CREATE FUNCTION "garantiDevamEdiyorMu"(garantiNo INTEGER)
RETURNS BOOLEAN
AS $$
DECLARE
    baslangic DATE;
    bitis     DATE;
BEGIN
    SELECT "baslangicTarihi", "bitisTarihi" INTO baslangic, bitis
    FROM "Garanti"
    WHERE "garantiNumarasi" = garantiNo;

    IF NOT FOUND THEN
        RAISE EXCEPTION '% numaralı garanti bulunamadı.', garantiNo;
    END IF;

    RETURN CURRENT_DATE BETWEEN baslangic AND bitis;
END;
$$ LANGUAGE plpgsql;


-- ---------------------------------------------------------------------
-- 4) stoktakiSaatleriListele
-- İş kuralı: Belirli bir markaya ya da fiyat aralığına göre stoktaki
-- saatler listelenebilir.
-- Sadece stoğu 0'dan büyük olan saatler gelir.
-- Bir parametre NULL verilirse o filtre uygulanmaz.
-- Marka adında büyük/küçük harf fark etmez ('casio' = 'Casio').
-- Örnekler:
--   SELECT * FROM "stoktakiSaatleriListele"('Casio', NULL, NULL);
--   SELECT * FROM "stoktakiSaatleriListele"(NULL, 5000, 15000);
--   SELECT * FROM "stoktakiSaatleriListele"(NULL, NULL, NULL);   -- hepsi
-- ---------------------------------------------------------------------
DROP FUNCTION IF EXISTS "stoktakiSaatleriListele"(VARCHAR, NUMERIC, NUMERIC);

CREATE FUNCTION "stoktakiSaatleriListele"(markaAdiFiltre VARCHAR,
                                          enDusukFiyat   NUMERIC,
                                          enYuksekFiyat  NUMERIC)
RETURNS TABLE (
    "saatNumarasi" INTEGER,
    "markaAdi"     VARCHAR,
    "model"        VARCHAR,
    "saatTuru"     VARCHAR,
    "fiyat"        NUMERIC,
    "stokMiktari"  INTEGER
)
AS $$
BEGIN
    RETURN QUERY
    SELECT s."saatNumarasi",
           m."markaAdi",
           s."model",
           CAST(CASE
                    WHEN EXISTS (SELECT 1 FROM "KolSaati"   k WHERE k."saatNumarasi" = s."saatNumarasi") THEN 'Kol saati'
                    WHEN EXISTS (SELECT 1 FROM "DuvarSaati" d WHERE d."saatNumarasi" = s."saatNumarasi") THEN 'Duvar saati'
                    WHEN EXISTS (SELECT 1 FROM "AkilliSaat" a WHERE a."saatNumarasi" = s."saatNumarasi") THEN 'Akıllı saat'
                END AS VARCHAR),
           s."fiyat",
           s."stokMiktari"
    FROM "Saat" s
    JOIN "Marka" m ON s."markaNumarasi" = m."markaNumarasi"
    WHERE s."stokMiktari" > 0
      AND (markaAdiFiltre IS NULL OR LOWER(m."markaAdi") = LOWER(markaAdiFiltre))
      AND (enDusukFiyat   IS NULL OR s."fiyat" >= enDusukFiyat)
      AND (enYuksekFiyat  IS NULL OR s."fiyat" <= enYuksekFiyat)
    ORDER BY m."markaAdi", s."fiyat";
END;
$$ LANGUAGE plpgsql;
