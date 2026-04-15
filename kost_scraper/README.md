# Kost Scraper ITS & UNAIR

Tool web scraping berbasis Python untuk mengumpulkan data kost di sekitar kampus ITS dan UNAIR Surabaya. Mampu mengambil data langsung dari Google Maps menggunakan simulasi browser.

## Fitur
- **Automation via Playwright:** Mendukung auto-scroll Google Maps untuk load semua data.
- **Geocoding & Distance Calculation:** Menghitung jarak realtime dari ITS dan UNAIR.
- **Deduplikasi Otomatis:** Membuang data duplikat agar hasil akhir bersih.
- **Filtering:** Filter radius jarak (default 5km) dan kebutuhan kontak HP.
- **Exporting:** Menyimpan hasil kedalam format `.xlsx` atau `.csv`.
- **Command Line Interface:** Mudah digunakan melalui terminal dengan arguments.

## Instalasi

1. Pastikan Anda sudah menginstal Python 3.9+
2. Install requirement library:
   ```bash
   pip install -r requirements.txt
   ```
3. Install browser untuk Playwright:
   ```bash
   playwright install chromium
   ```

## Cara Menjalankan

Masuk ke folder `kost_scraper`, lalu jalankan melalui CLI.

Command standard (radius 5km, output `data/kost_its_unair.xlsx`):
```bash
python scrape_kost.py
```

Command kustom:
```bash
# Menentukan radius 3km dan menyimpan ke file CSV
python scrape_kost.py --radius 3 --output data/hasil_3km.csv

# Hanya ambil data yang ada nomor HP (kalau berhasil mengekstrak nomornya), non-headless untuk lihat prosesnya
python scrape_kost.py --no-headless --phone-only

# Filter keyword secara spesifik
python scrape_kost.py --keywords "kost murah sekitar ITS" "kost putri dekat UNAIR"
```

## Struktur Proyek

- `scrape_kost.py` : Script CLI Utama
- `src/` : Folder modules (data processor, scrapers, utils)
- `data/` : Folder default untuk output Excel/CSV
- `logs/` : Folder untuk hasil log

## Catatan
- Scraping Maps sangat rentan pada perubahan selector UI. Jika terjadi error, silakan merujuk kepada `logs/scraper.log`.
- Tools bisa diperluas untuk menscrape OLX atau Mamikos di dalam module `src/scrapers/`.
