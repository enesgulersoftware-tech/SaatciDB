-- Çalıştırma sırası: 01_tablolar.sql -> 02_veriler.sql -> 03_fonksiyonlar.sql -> 04_tetikleyiciler.sql
-- Bu dosya örnek veriler eklendikten SONRA çalıştırılmalıdır. Önce çalışırsa
-- 02_veriler.sql'deki satışlar stokları ikinci kez düşürür.
-- Dosya tekrar tekrar çalıştırılabilir: tetikleyiciler önce silinip yeniden oluşturulur.

-- ---------------------------------------------------------------------
-- 1) stokKontrolTR
-- İş kuralı: Stokta olmayan bir saatin satışı yapılamaz.
-- SatisDetayi'ne satır eklenmeden ÖNCE çalışır. Satılmak istenen adet
-- stoktan fazlaysa hata verir ve satır eklenmez.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION "stokKontrolEt"()
RETURNS TRIGGER
AS $$
DECLARE
    mevcutStok INTEGER;
BEGIN
    SELECT "stokMiktari" INTO mevcutStok
    FROM "Saat"
    WHERE "saatNumarasi" = NEW."saatNumarasi";

    IF mevcutStok < NEW."satilanAdet" THEN
        RAISE EXCEPTION 'Yetersiz stok: % numaralı saatten stokta % adet var, % adet satılmak isteniyor.',
            NEW."saatNumarasi", mevcutStok, NEW."satilanAdet";
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS "stokKontrolTR" ON "SatisDetayi";

CREATE TRIGGER "stokKontrolTR"
BEFORE INSERT ON "SatisDetayi"
FOR EACH ROW
EXECUTE FUNCTION "stokKontrolEt"();


-- ---------------------------------------------------------------------
-- 2) satisStokAzaltTR
-- İş kuralı: Bir saat satıldığında stoğu, satılan adet kadar azalır.
-- SatisDetayi'ne satır eklendikten SONRA çalışır.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION "satisStokAzalt"()
RETURNS TRIGGER
AS $$
BEGIN
    UPDATE "Saat"
    SET "stokMiktari" = "stokMiktari" - NEW."satilanAdet"
    WHERE "saatNumarasi" = NEW."saatNumarasi";

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS "satisStokAzaltTR" ON "SatisDetayi";

CREATE TRIGGER "satisStokAzaltTR"
AFTER INSERT ON "SatisDetayi"
FOR EACH ROW
EXECUTE FUNCTION "satisStokAzalt"();


-- ---------------------------------------------------------------------
-- 3) fiyatDegisikligiTR
-- İş kuralı: Bir saatin fiyatı değiştiğinde değişiklik fiyat geçmişine
-- kaydedilir.
-- Saat güncellendikten SONRA çalışır. Sadece fiyat değiştiyse FiyatGecmisi'ne
-- yeni bir satır ekler (eski fiyat OLD'dan, yeni fiyat NEW'den gelir,
-- tarih DEFAULT ile otomatik yazılır). Stok gibi başka bir sütun
-- değiştiğinde kayıt eklenmez.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION "fiyatDegisikligiKaydet"()
RETURNS TRIGGER
AS $$
BEGIN
    IF NEW."fiyat" <> OLD."fiyat" THEN
        INSERT INTO "FiyatGecmisi" ("saatNumarasi", "eskiFiyat", "yeniFiyat")
        VALUES (NEW."saatNumarasi", OLD."fiyat", NEW."fiyat");
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS "fiyatDegisikligiTR" ON "Saat";

CREATE TRIGGER "fiyatDegisikligiTR"
AFTER UPDATE ON "Saat"
FOR EACH ROW
EXECUTE FUNCTION "fiyatDegisikligiKaydet"();


-- ---------------------------------------------------------------------
-- 4) parcaStokAzaltTR
-- İş kuralı: Tamirde kullanılan yedek parçanın stoğu azalır.
-- TamirParca'ya satır eklendikten SONRA çalışır. Stok yetmiyorsa anlaşılır
-- bir hata verir ve satır eklenmez.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION "parcaStokAzalt"()
RETURNS TRIGGER
AS $$
DECLARE
    mevcutStok INTEGER;
BEGIN
    SELECT "stokMiktari" INTO mevcutStok
    FROM "YedekParca"
    WHERE "parcaNumarasi" = NEW."parcaNumarasi";

    IF mevcutStok < NEW."kullanilanAdet" THEN
        RAISE EXCEPTION 'Yetersiz parça stoğu: % numaralı parçadan stokta % adet var, % adet kullanılmak isteniyor.',
            NEW."parcaNumarasi", mevcutStok, NEW."kullanilanAdet";
    END IF;

    UPDATE "YedekParca"
    SET "stokMiktari" = "stokMiktari" - NEW."kullanilanAdet"
    WHERE "parcaNumarasi" = NEW."parcaNumarasi";

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS "parcaStokAzaltTR" ON "TamirParca";

CREATE TRIGGER "parcaStokAzaltTR"
AFTER INSERT ON "TamirParca"
FOR EACH ROW
EXECUTE FUNCTION "parcaStokAzalt"();


-- ---------------------------------------------------------------------
-- 5) teslimTarihiTR
-- İş kuralı: Tamir durumu "teslim edildi" yapıldığında teslim tarihi
-- bugünün tarihi olur.
-- TamirKaydi güncellenmeden ÖNCE çalışır ve yazılacak satırı (NEW)
-- değiştirir. Sadece durum "teslim edildi"ye yeni geçtiyse çalışır.
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION "teslimTarihiAta"()
RETURNS TRIGGER
AS $$
BEGIN
    IF NEW."durumu" = 'teslim edildi' AND OLD."durumu" <> 'teslim edildi' THEN
        NEW."teslimTarihi" := CURRENT_DATE;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS "teslimTarihiTR" ON "TamirKaydi";

CREATE TRIGGER "teslimTarihiTR"
BEFORE UPDATE ON "TamirKaydi"
FOR EACH ROW
EXECUTE FUNCTION "teslimTarihiAta"();
