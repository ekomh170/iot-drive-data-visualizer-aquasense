# IoT Drive Data Visualizer

Program Python yang mengambil data dari Google Drive memakai Google Drive API, lalu menampilkannya dalam bentuk visual. Tugas lanjutan mata kuliah IoT.

Data yang diambil adalah gambar webcam yang diunggah program Tugas 14 ke folder `IoT-Webcam-Captures`. Program mengunduh gambar yang belum ada di laptop, lalu menampilkan galeri dan grafik dalam satu jendela.

## Identitas

| Data        | Isi                              |
| ----------- | -------------------------------- |
| Nama        | Eko Muchamad Haryono             |
| NIM         | 0110223079                       |
| Kelompok    | AquaSense - Automatic Rain Gauge |
| Mata kuliah | IoT, Kelas Senin                 |

## Tugas

Kode Python: gunakan API untuk fetch data dari Google Drive, dan tampilkan output visual menggunakan Python.

## Kebutuhan

- Python 3.10 atau lebih baru
- Akun Google yang dipakai di Tugas 14
- Folder `IoT-Webcam-Captures` di Google Drive yang berisi gambar dari program Tugas 14

## Pengaturan Google Drive API

Program ini memakai project Google Cloud dan OAuth client yang sama dengan Tugas 14. Salin file `credentials/credentials.json` dari project Tugas 14 ke folder `credentials/` di project ini.

Scope yang dipakai sama, yaitu `drive.file`. Dengan scope ini program hanya bisa membaca file yang dibuat oleh aplikasi yang sama, jadi gambar dari program webcam bisa dibaca, tetapi file lain di Drive tidak.

Selama aplikasi di Google Auth Platform masih berstatus **Testing**, login hanya berlaku 7 hari. Setelah itu program meminta login ulang di browser. Supaya tidak perlu login ulang setiap minggu, ubah statusnya menjadi **In production** di menu **Audience**. Scope `drive.file` tidak memerlukan verifikasi dari Google.

## Cara menjalankan

Pasang library:

```
pip install -r requirements.txt
```

Salin `.env.example` menjadi `.env`. Nilai bawaannya sudah bisa dipakai.

| Variabel            | Bawaan                | Arti                                    |
| ------------------- | --------------------- | --------------------------------------- |
| `DRIVE_FOLDER_NAME` | `IoT-Webcam-Captures` | Nama folder di Google Drive yang dibaca |
| `DOWNLOAD_DIR`      | `downloads`           | Folder lokal untuk hasil unduhan        |

Jalankan:

```
python main.py
```

Saat pertama dijalankan, browser terbuka untuk login Google. Token disimpan di `credentials/token.json`, jadi login berikutnya tidak perlu browser.

Program berjalan sekali setiap perintah dijalankan, tidak otomatis berulang. Urutannya:

1. Mencari semua folder `IoT-Webcam-Captures` di Google Drive, termasuk folder yang sudah dipindahkan dari halaman utama My Drive.
2. Membaca daftar semua gambar di setiap folder, termasuk di subfolder tanggal.
3. Mengunduh gambar yang belum ada ke `downloads/<tanggal>/`. Gambar yang sudah pernah diunduh dilewati.
4. Menyimpan daftar gambar ke `output/daftar_gambar.csv`.
5. Membuat tampilan visual, menyimpannya ke `output/dashboard.png`, lalu membukanya di jendela baru.

Program Tugas 14 hanya mencari folder `IoT-Webcam-Captures` di halaman utama My Drive. Kalau folder itu dipindahkan, program Tugas 14 membuat folder baru dengan nama yang sama. Karena itu program ini membaca semua folder dengan nama tersebut, bukan hanya yang ada di halaman utama.

Untuk menyimpan gambar tanpa membuka jendela:

```
python main.py --no-show
```

## Tampilan yang dihasilkan

| Bagian                     | Isi                                                                                                |
| -------------------------- | -------------------------------------------------------------------------------------------------- |
| Ringkasan                  | Jumlah gambar, total ukuran, jumlah hari, dan waktu data diambil                                   |
| Gambar terbaru             | 8 gambar terakhir beserta waktu pengambilannya                                                     |
| Waktu pengambilan per hari | Satu baris per tanggal, satu titik per gambar. Jarak antartitik menunjukkan jarak antargambar      |
| Ukuran file per gambar     | Ukuran tiap gambar dalam KB. Gambar yang gelap atau rusak biasanya jauh lebih kecil dari yang lain |

Waktu pengambilan dibaca dari nama file (`webcam_YYYY-MM-DD_HH-MM-SS.jpg`). Kalau nama file tidak sesuai pola itu, yang dipakai adalah waktu unggah dari Google Drive.

## Hasil uji

Program dijalankan pada 22 Desember 2026 pukul 22:49 di laptop Windows 10 dengan Python 3.10.

| Data                               | Hasil                                                   |
| ---------------------------------- | ------------------------------------------------------- |
| Folder `IoT-Webcam-Captures`       | 2 folder                                                |
| Gambar yang ditemukan              | 8 gambar                                                |
| Gambar yang diunduh                | 8 gambar baru, 0 sudah ada sebelumnya                   |
| Total ukuran                       | 350 KB                                                  |
| Waktu pengambilan                  | 15 Desember 2026, pukul 21:37:40 sampai 22:18:13        |
| Ukuran terkecil                    | 41 KB (`webcam_2026-12-15_21-38-58.jpg`)                |
| Ukuran terbesar                    | 47 KB (`webcam_2026-12-15_22-16-19.jpg`)                |
| File yang dihasilkan               | `output/daftar_gambar.csv` dan `output/dashboard.png`   |

Folder pertama berisi 5 gambar (pukul 21:37 sampai 21:53) dan sudah dipindahkan dari halaman utama My Drive. Folder kedua dibuat program Tugas 14 pukul 22:16 dan berisi 3 gambar (pukul 22:16 sampai 22:18). Kedua folder terbaca, jadi kedelapan gambar ikut ditampilkan.

Ukuran semua gambar antara 41 KB dan 47 KB. Tidak ada gambar yang jauh lebih kecil dari yang lain, jadi tidak ada tanda gambar gelap atau rusak.

Isi `logs/app.log` saat program dijalankan:

```
2026-12-22 22:49:28 | INFO    | Ditemukan 8 gambar di 2 folder IoT-Webcam-Captures
2026-12-22 22:49:29 | INFO    | Diunduh: webcam_2026-12-15_21-37-40.jpg (43 KB)
2026-12-22 22:49:30 | INFO    | Diunduh: webcam_2026-12-15_21-38-58.jpg (41 KB)
2026-12-22 22:49:31 | INFO    | Diunduh: webcam_2026-12-15_21-43-50.jpg (46 KB)
2026-12-22 22:49:32 | INFO    | Diunduh: webcam_2026-12-15_21-48-51.jpg (43 KB)
2026-12-22 22:51:12 | INFO    | Diunduh: webcam_2026-12-15_21-53-51.jpg (43 KB)
2026-12-22 22:51:13 | INFO    | Diunduh: webcam_2026-12-15_22-16-19.jpg (47 KB)
2026-12-22 22:51:14 | INFO    | Diunduh: webcam_2026-12-15_22-17-56.jpg (44 KB)
2026-12-22 22:51:15 | INFO    | Diunduh: webcam_2026-12-15_22-18-13.jpg (43 KB)
2026-12-22 22:51:15 | INFO    | 8 gambar baru diunduh, 0 sudah ada sebelumnya.
2026-12-22 22:51:15 | INFO    | Daftar gambar disimpan: output\daftar_gambar.csv
2026-12-22 22:51:16 | INFO    | Tampilan visual disimpan: output\dashboard.png
```

## Struktur project

```
iot-drive-data-visualizer-aquasense/
├── main.py                       alur utama program
├── drive_visualizer/
│   ├── config.py                 membaca .env
│   ├── logger.py                 log ke terminal dan logs/app.log
│   ├── drive_client.py           login, membaca isi folder, dan mengunduh dari Drive
│   └── visualize.py              galeri dan grafik dengan matplotlib
├── credentials/                  credentials.json dan token.json, tidak diunggah ke GitHub
├── downloads/                    gambar hasil unduhan
└── output/                       dashboard.png dan daftar_gambar.csv
```
