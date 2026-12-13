-- ---------- 1) tamirToplamUcreti ----------
DROP FUNCTION IF EXISTS "tamirToplamUcreti"(INTEGER);

CREATE FUNCTION "tamirToplamUcreti"(tamirNo INTEGER)
RETURNS NUMERIC
AS $$
DECLARE
    iscilik     NUMERIC;
    parcaToplam NUMERIC;
BEGIN
    SELECT "iscilikUcreti" INTO iscilik
    FROM "TamirKaydi"
    WHERE "tamirNumarasi" = tamirNo;

    IF NOT FOUND THEN
        RAISE EXCEPTION '% numaralı tamir kaydı bulunamadı.', tamirNo;
    END IF;

    SELECT COALESCE(SUM(tp."kullanilanAdet" * yp."fiyati"), 0) INTO parcaToplam
    FROM "TamirParca" tp
    JOIN "YedekParca" yp ON tp."parcaNumarasi" = yp."parcaNumarasi"
    WHERE tp."tamirNumarasi" = tamirNo;

    RETURN iscilik + parcaToplam;
END;
$$ LANGUAGE plpgsql;


-- ---------- 2) satisToplamTutari ----------
DROP FUNCTION IF EXISTS "satisToplamTutari"(INTEGER);

CREATE FUNCTION "satisToplamTutari"(satisNo INTEGER)
RETURNS NUMERIC
AS $$
DECLARE
    toplam NUMERIC;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM "Satis" WHERE "satisNumarasi" = satisNo) THEN
        RAISE EXCEPTION '% numaralı satış bulunamadı.', satisNo;
    END IF;

    SELECT COALESCE(SUM("satilanAdet" * "birimFiyat"), 0) INTO toplam
    FROM "SatisDetayi"
    WHERE "satisNumarasi" = satisNo;

    RETURN toplam;
END;
$$ LANGUAGE plpgsql;


-- ---------- 3) garantiDevamEdiyorMu ----------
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


-- ---------- 4) stoktakiSaatleriListele ----------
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
