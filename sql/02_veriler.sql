-- =====================================================================
-- 02_veriler.sql : SaatciDB örnek verileri
-- Çalıştırma sırası: önce 01_tablolar.sql, sonra bu dosya.
-- SERIAL numaralar 1'den başlar. Yorumlardaki numaralar bu sıraya göredir.
-- Bu yüzden bu dosyayı her zaman 01_tablolar.sql'den hemen sonra çalıştır.
-- =====================================================================


-- ---------- ADRES ----------

INSERT INTO "Il" ("plakaKodu", "adi") VALUES
    (6,  'Ankara'),
    (16, 'Bursa'),
    (34, 'İstanbul'),
    (41, 'Kocaeli'),
    (54, 'Sakarya');

INSERT INTO "Ilce" ("ilPlakaKodu", "adi") VALUES
    (54, 'Serdivan'),      -- 1
    (54, 'Adapazarı'),     -- 2
    (54, 'Erenler'),       -- 3
    (34, 'Kadıköy'),       -- 4
    (34, 'Beşiktaş'),      -- 5
    (6,  'Çankaya'),       -- 6
    (41, 'İzmit'),         -- 7
    (16, 'Nilüfer');       -- 8


-- ---------- KISILER ----------
-- 1-7 müşteri, 7-10 personel.
-- 7 numaralı kişi hem müşteri hem personel (kalıtımdaki örtüşme / overlap).

INSERT INTO "Kisi" ("isim", "soyIsim", "telefonNumarasi", "ikametgah") VALUES
    ('Ahmet',  'Yılmaz',  '05321112233', 1),   -- 1
    ('Ayşe',   'Demir',   '05332223344', 2),   -- 2
    ('Mehmet', 'Kaya',    '05343334455', 4),   -- 3
    ('Zeynep', 'Çelik',   '05354445566', 6),   -- 4
    ('Mustafa','Şahin',   '05365556677', 7),   -- 5
    ('Elif',   'Arslan',  '05376667788', 8),   -- 6
    ('Burak',  'Koç',     '05387778899', 3),   -- 7
    ('Selin',  'Aydın',   '05398889900', 1),   -- 8
    ('Emre',   'Öztürk',  '05401112233', 2),   -- 9
    ('Hasan',  'Usta',    '05412223344', 1);   -- 10

INSERT INTO "Musteri" ("kisiNumarasi", "ePosta", "kayitTarihi") VALUES
    (1, 'ahmet.yilmaz@mail.com',  '2024-03-15'),
    (2, 'ayse.demir@mail.com',    '2025-06-20'),
    (3, 'mehmet.kaya@mail.com',   '2025-11-02'),
    (4, NULL,                     '2026-09-05'),   -- e-postası bilinmiyor
    (5, 'mustafa.sahin@mail.com', '2026-11-05'),
    (6, 'elif.arslan@mail.com',   '2026-12-05'),   -- hiç satışı/tamiri yok (silme denemesi için)
    (7, 'burak.koc@mail.com',     '2026-12-01');

INSERT INTO "Personel" ("kisiNumarasi", "maas", "iseBaslamaTarihi", "gorev") VALUES
    (7,  32000.00, '2023-04-01', 'tamirci'),
    (8,  30000.00, '2022-09-01', 'satış elemanı'),
    (9,  28500.00, '2024-01-15', 'satış elemanı'),
    (10, 35000.00, '2020-02-10', 'tamirci');


-- ---------- SAATLER ----------

INSERT INTO "Marka" ("markaAdi") VALUES
    ('Casio'),     -- 1
    ('Seiko'),     -- 2
    ('Citizen'),   -- 3
    ('Apple'),     -- 4
    ('Samsung'),   -- 5
    ('Lowell');    -- 6

INSERT INTO "Tedarikci" ("firmaAdi", "telefonNumarasi") VALUES
    ('Zaman Saat Toptan',        '02125550101'),   -- 1
    ('Anadolu Saat Dağıtım',     '02165550202'),   -- 2
    ('Teknoloji Market Toptan',  '02125550303'),   -- 3
    ('Ev Dekor Tedarik',         '02645550404');   -- 4

-- 1-4 kol saati, 5-7 duvar saati, 8-10 akıllı saat
INSERT INTO "Saat" ("model", "fiyat", "stokMiktari", "markaNumarasi", "tedarikciNumarasi") VALUES
    ('G-Shock GA-2100',     4800.00,  6, 1, 1),   -- 1
    ('5 Sports SRPD55',     9500.00,  3, 2, 2),   -- 2
    ('Eco-Drive BM8180',    7800.00,  4, 3, 2),   -- 3
    ('MTP-1302',            2100.00, 10, 1, 1),   -- 4
    ('IQ-62',               1200.00,  5, 1, 4),   -- 5
    ('00818 Retro',          850.00,  8, 6, 4),   -- 6
    ('21407 Classic',       1450.00,  0, 6, 4),   -- 7  stokta yok
    ('Watch Series 10',    19500.00,  2, 4, 3),   -- 8
    ('Galaxy Watch 7',     12000.00,  3, 5, 3),   -- 9
    ('Watch SE',           10500.00,  4, 4, 3);   -- 10

INSERT INTO "KolSaati" ("saatNumarasi", "mekanizmaTuru", "suGecirmezlikDerecesi", "kayisTipi") VALUES
    (1, 'quartz',   '200m', 'reçine'),
    (2, 'otomatik', '100m', 'çelik'),
    (3, 'solar',    '100m', 'deri'),
    (4, 'quartz',   '30m',  'çelik');

INSERT INTO "DuvarSaati" ("saatNumarasi", "pilTuru", "pilAdeti") VALUES
    (5, 'AA', 1),
    (6, 'AA', 1),
    (7, 'C',  2);

INSERT INTO "AkilliSaat" ("saatNumarasi", "pilOmru", "suGecirmezlikDerecesi", "kayisTipi") VALUES
    (8,  18, '50m', 'silikon'),   -- pil ömrü saat cinsinden
    (9,  40, '50m', 'silikon'),
    (10, 18, '50m', 'örgü');

-- Geçmiş fiyat değişiklikleri. Son yeniFiyat, Saat tablosundaki güncel fiyatla aynı.
INSERT INTO "FiyatGecmisi" ("saatNumarasi", "eskiFiyat", "yeniFiyat", "degisiklikTarihi") VALUES
    (1, 4500.00,  4800.00,  '2026-01-10 10:30:00'),
    (8, 18000.00, 19500.00, '2026-03-01 09:15:00'),
    (5, 1100.00,  1200.00,  '2026-06-15 14:00:00');


-- ---------- SATIS VE GARANTI ----------
-- Her satış detayı satırının kendi garantisi var (bire-bir).
-- Garanti, SatisDetayi'den önce eklenmeli çünkü garantiNumarasi NOT NULL.
-- Garanti süresi 2 yıl, başlangıç = satış tarihi. 1 numaralı garantinin süresi dolmuş.

INSERT INTO "Garanti" ("baslangicTarihi", "bitisTarihi") VALUES
    ('2024-03-15', '2026-03-15'),   -- 1  süresi dolmuş
    ('2025-06-20', '2027-06-20'),   -- 2
    ('2025-06-20', '2027-06-20'),   -- 3
    ('2025-11-02', '2027-11-02'),   -- 4
    ('2026-02-14', '2028-02-14'),   -- 5
    ('2026-09-05', '2028-09-05'),   -- 6
    ('2026-09-05', '2028-09-05'),   -- 7
    ('2026-12-01', '2028-12-01'),   -- 8
    ('2026-12-01', '2028-12-01');   -- 9

-- toplamTutar = ilgili SatisDetayi satırlarındaki (satilanAdet x birimFiyat) toplamı
INSERT INTO "Satis" ("satisTarihi", "odemeTuru", "toplamTutar", "musteriNumarasi", "personelNumarasi") VALUES
    ('2024-03-15', 'nakit',        4500.00, 1, 8),   -- 1
    ('2025-06-20', 'kredi kartı', 19200.00, 2, 9),   -- 2
    ('2025-11-02', 'kredi kartı', 19000.00, 3, 8),   -- 3
    ('2026-02-14', 'havale',      12000.00, 1, 9),   -- 4
    ('2026-09-05', 'nakit',        9900.00, 4, 8),   -- 5
    ('2026-12-01', 'kredi kartı', 12200.00, 7, 9);   -- 6

-- birimFiyat, satış anındaki fiyattır. Sonradan değişen fiyatlar eski satışları etkilemez.
INSERT INTO "SatisDetayi" ("satisNumarasi", "saatNumarasi", "satilanAdet", "garantiNumarasi", "birimFiyat") VALUES
    (1, 1,  1, 1,  4500.00),
    (2, 8,  1, 2, 18000.00),
    (2, 5,  1, 3,  1200.00),
    (3, 2,  2, 4,  9500.00),
    (4, 9,  1, 5, 12000.00),
    (5, 3,  1, 6,  7800.00),
    (5, 4,  1, 7,  2100.00),
    (6, 10, 1, 8, 10500.00),
    (6, 6,  2, 9,   850.00);


-- ---------- TAMIR ----------

INSERT INTO "YedekParca" ("adi", "fiyati", "stokMiktari") VALUES
    ('CR2016 pil',          40.00, 30),   -- 1
    ('SR626SW pil',         35.00, 25),   -- 2
    ('Mineral saat camı',  250.00,  5),   -- 3
    ('Cam contası',         30.00, 15),   -- 4
    ('Deri kayış 20mm',    180.00,  8),   -- 5
    ('Kurma kolu',          90.00,  6);   -- 6

-- Tamiri yapan personel her zaman tamirci (7 veya 10).
-- Teslim edilmeyenlerde teslimTarihi boş (NULL).
INSERT INTO "TamirKaydi" ("getirilmeTarihi", "arizaAciklamasi", "iscilikUcreti", "durumu",
                          "teslimTarihi", "saatMarka", "saatModel", "musteriNumarasi", "personelNumarasi") VALUES
    ('2026-10-10', 'Pil bitmiş, saat durmuş.',             50.00, 'teslim edildi', '2026-10-11', 'Casio',   'A158W',   2, 10),  -- 1
    ('2026-11-05', 'Cam çatlamış.',                       300.00, 'teslim edildi', '2026-11-12', 'Seiko',   NULL,      5, 10),  -- 2
    ('2026-12-03', 'Saat geri kalıyor, bakım istendi.',   400.00, 'tamirde',       NULL,         'Citizen', 'BM8180',  3, 7),   -- 3
    ('2026-12-07', 'Kayış kopmuş.',                        80.00, 'tamirde',       NULL,         'Casio',   'MTP-1302',1, 10),  -- 4
    ('2026-12-09', 'Kurma kolu çıkmış.',                  150.00, 'bekliyor',      NULL,         'Fossil',  NULL,      4, 7);   -- 5

-- 3 ve 5 numaralı tamirlerde parça kullanılmadı, bu yüzden burada satırları yok.
INSERT INTO "TamirParca" ("parcaNumarasi", "tamirNumarasi", "kullanilanAdet") VALUES
    (1, 1, 1),   -- 1. tamir: 1 CR2016 pil
    (3, 2, 1),   -- 2. tamir: 1 saat camı
    (4, 2, 1),   -- 2. tamir: 1 cam contası
    (5, 4, 1);   -- 4. tamir: 1 deri kayış
