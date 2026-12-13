# Saatçi Yönetim Sistemi

BSM 211 Veritabanı Yönetim Sistemleri dersi dönem projesi.
Saat satışı ve tamiri yapan bir dükkân için PostgreSQL veritabanı ve Python (Tkinter) masaüstü uygulaması.

## Klasörler
- `sql/`: Veritabanını oluşturan SQL dosyaları
- `uygulama/`: Python uygulaması

## Kurulum
1. PostgreSQL'de `SaatciDB` adında bir veritabanı oluşturun.
2. `sql/` klasöründeki dosyaları sırayla çalıştırın:
   `01_tablolar.sql` → `02_veriler.sql` → `03_fonksiyonlar.sql` → `04_tetikleyiciler.sql`
3. Gerekli paketleri kurun (Ubuntu):
   `sudo apt install python3-tk python3-psycopg2`
4. Uygulamayı çalıştırın:
   `cd uygulama`
   `python3 uygulama.py`
5. Açılışta PostgreSQL (postgres kullanıcısı) şifresi sorulur.

## Uygulama
- **Saat Arama:** Marka ve fiyat aralığına göre stoktaki saatleri arama (stoktakiSaatleriListele)
- **Müşteriler:** Müşteri arama, ekleme, güncelleme, silme
- **Satışlar:** Satış ekleme (satisToplamTutari), silme, garanti durumu (garantiDevamEdiyorMu)
- **Tamirler:** Tamir ücretleri (tamirToplamUcreti), durum güncelleme
