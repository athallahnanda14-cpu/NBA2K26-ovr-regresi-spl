# Bobot Atribut Overall Rating NBA 2K26 dengan Regresi Linier dan SPL

Program dan data untuk makalah IF2123 Aljabar Linier dan Geometri, Teknik Informatika ITB, Semester I 2026/2027:
**"Analisis Bobot Atribut terhadap Overall Rating Pemain NBA 2K26 Menggunakan Regresi Linier Berganda Melalui Sistem Persamaan Linier"**.

Athallah Nanda Andita (13525148)

Overall Rating (OVR) pemain dimodelkan sebagai kombinasi linier dari 12 atribut. Bobot setiap atribut dicari dengan regresi linier berganda: persamaan normal (AᵀA)β = Aᵀy diselesaikan dengan eliminasi Gauss (pivoting sebagian) yang ditulis sendiri, lalu dicocokkan dengan NumPy. Model dibuat terpisah untuk point guard (PG) dan center (C).

| | PG | C |
|---|---|---|
| Jumlah pemain | 53 | 61 |
| R² | 0,919 | 0,742 |
| MAE leave-one-out (poin OVR) | 2,32 | 3,03 |
| Tiga atribut berbobot terbesar | Three-Point Shot, Ball Handle, Pass Accuracy | Interior Defense, Driving Layup, Defensive Rebound |

## Struktur repositori

```
NBA2K26-ovr-regresi-spl/
├── src/
│   ├── baca_data.py           membaca tangkapan layar Roster Viewer menjadi CSV
│   ├── ocr_lib.py             fungsi pembaca gambar (judul kolom, nama, posisi, angka)
│   ├── regresi_nba2k26.py     eliminasi Gauss, regresi, dan uji leave-one-out
│   └── grafik_kolom.py        membuat Gambar 1 makalah
├── model/                     contoh digit dan huruf berlabel untuk pembaca angka
├── data/
│   └── data_nba2k26_pg_c.csv  data 114 pemain yang dipakai di makalah
├── hasil/
│   ├── hasil_regresi.txt      keluaran regresi_nba2k26.py
│   └── gambar_1_kolom.png     Gambar 1 makalah
├── screenshot_data/           120 tangkapan layar Roster Viewer, sumber data makalah
├── requirements.txt
└── README.md
```

## Data

Data diambil pada 21 Desember 2026 dari mode MyNBA di NBA 2K26 (era modern, musim 2025-2026, roster resmi pembaruan terakhir, sebelum simulasi pertandingan dijalankan). Untuk setiap tim diambil empat tangkapan layar Roster Viewer (tampilan Detailed) untuk baris pemain PG dan empat untuk baris pemain C.

Tim: Boston Celtics, Charlotte Hornets, Dallas Mavericks, Denver Nuggets, Detroit Pistons, Golden State Warriors, Houston Rockets, Los Angeles Lakers, Minnesota Timberwolves, New York Knicks, Oklahoma City Thunder, Portland Trail Blazers, San Antonio Spurs, Utah Jazz, Washington Wizards.

Atribut: Driving Layup, Close Shot, Mid-Range Shot, Three-Point Shot, Ball Handle, Pass Accuracy, Interior Defense, Perimeter Defense, Block, Defensive Rebound, Speed, Strength.

Seluruh 120 tangkapan layar ada di folder `screenshot_data/` (sekitar 225 MB). Nama file mengikuti urutan pengambilan, dan setiap empat file berurutan adalah satu kelompok baris (PG atau C) dari satu tim. Hasil pembacaannya ada di `data/data_nba2k26_pg_c.csv`.

## Menjalankan

Semua perintah dijalankan dari folder utama repositori.

Kebutuhan:
- Python 3
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki), hanya untuk `baca_data.py`. Di Windows, pasang di lokasi bawaan `C:\Program Files\Tesseract-OCR`.

```
pip install -r requirements.txt
```

Regresi dengan data makalah:
```
python src/regresi_nba2k26.py
```

Membaca ulang seluruh tangkapan layar (sekitar 1 sampai beberapa menit), lalu membandingkannya dengan data makalah:
```
python src/baca_data.py
```

Membaca folder tangkapan layar lain:
```
python src/baca_data.py "path/ke/folder"
```

Membuat ulang Gambar 1:
```
python src/grafik_kolom.py
```

Koordinat potongan gambar di `src/ocr_lib.py` disesuaikan dengan tangkapan layar selebar 2559 piksel.

## Tautan

- Makalah: [tautan makalah di website dosen]
- Video penjelasan: [tautan YouTube]
