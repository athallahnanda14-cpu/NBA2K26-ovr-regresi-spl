"""Membaca tangkapan layar Roster Viewer NBA 2K26 dan menyimpan data pemain PG dan C ke CSV.

Pemakaian (dari folder utama repositori):
    python src/baca_data.py [folder_tangkapan_layar]

Jika folder tidak diberikan, program membaca folder screenshot_data
(120 tangkapan layar dari 15 tim). Hasilnya disimpan di data/data_hasil_baca.csv.
"""
import csv
import glob
import os
import re
import sys

from ocr_lib import ROW_Y, header_left, load, read_digits, read_pos, read_text, team_name

FOLDER_UTAMA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER_SS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(FOLDER_UTAMA, 'screenshot_data')
FILE_HASIL = os.path.join(FOLDER_UTAMA, 'data', 'data_hasil_baca.csv')
FILE_ACUAN = os.path.join(FOLDER_UTAMA, 'data', 'data_nba2k26_pg_c.csv')

TIM = ['Golden State Warriors', 'Oklahoma City Thunder', 'Los Angeles Lakers', 'Boston Celtics', 'New York Knicks',
       'Denver Nuggets', 'San Antonio Spurs', 'Minnesota Timberwolves', 'Houston Rockets', 'Dallas Mavericks',
       'Charlotte Hornets', 'Washington Wizards', 'Utah Jazz', 'Detroit Pistons', 'Portland Trail Blazers']

# Kolom yang dibaca dari tiap layar, dan nama kolomnya di CSV.
LAYAR1 = ['RATING', 'LAYUP', 'CLOSE', 'MID', '3PT']
LAYAR2 = ['BALL', 'PASS', 'IDEF', 'PDEF']
LAYAR3 = ['BLOCK', 'DREB', 'SPEED', 'STR']
NAMA_KOLOM = {'RATING': 'OVR', 'LAYUP': 'Driving Layup', 'CLOSE': 'Close Shot', 'MID': 'Mid-Range Shot',
              '3PT': 'Three-Point Shot', 'BALL': 'Ball Handle', 'PASS': 'Pass Accuracy', 'IDEF': 'Interior Defense',
              'PDEF': 'Perimeter Defense', 'BLOCK': 'Block', 'DREB': 'Defensive Rebound', 'SPEED': 'Speed',
              'STR': 'Strength'}

# Salah baca nama yang tidak tertangani oleh pembersihan otomatis, diperbaiki dengan melihat gambar aslinya.
KOREKSI_NAMA = {'P. Soencer': 'P. Spencer', 'LJ. Cryer': 'L.J. Cryer', 'K. Fillpowski': 'K. Filipowski',
                'D. Holmes I': 'D. Holmes II'}
# Nama yang gagal terbaca sama sekali, dikenali dari tim, posisi, dan OVR-nya.
KOREKSI_KOSONG = {('Los Angeles Lakers', 'C', 72): 'D. Timme'}


def jenis_layar(h):
    if 'RATING' in h and 'LAYUP' in h:
        return 1
    if 'BALL' in h and 'PDEF' in h:
        return 2
    if 'DREB' in h and 'BLOCK' in h and 'STEAL' in h:
        return 3
    return 4


def cocokkan_tim(teks):
    rapat = re.sub(r'[^a-z]', '', teks.lower())
    for t in TIM:
        if rapat.startswith(t.replace(' ', '').lower()):
            return t
    return teks


def bersihkan_nama(mentah):
    """Buang ikon di belakang nama (terbaca sebagai '2,', '[}#', dll.) dan perbaiki salah baca huruf yang umum."""
    kata = []
    for k in mentah.split():
        if re.search(r'[^A-Za-z.,\'|-]', k) or set(k) <= {'|'}:
            break
        kata.append(k)
    nama = ' '.join(kata)
    nama = re.sub(r'^[|l]\.', 'I.', nama)                 # 'l.' atau '|.' di awal seharusnya huruf I
    nama = nama.replace(',.', '.')
    nama = re.sub(r'^((?:[A-Z]\.)+)(?=[A-Z][a-z])', r'\1 ', nama)  # 'L.Doncic' menjadi 'L. Doncic'
    nama = re.sub(r'\bIll\b', 'III', nama)
    return KOREKSI_NAMA.get(nama, nama)


def baca_semua(files):
    kelompok, cur = [], None
    for f in files:
        img = load(f)
        if img is None:
            print(f'  gagal dibuka, dilewati: {os.path.basename(f)}')
            continue
        h = header_left(img)
        k = jenis_layar(h)
        if k == 1:
            cur = {'tim': cocokkan_tim(team_name(img)), 'files': [f], 'rows': []}
            kelompok.append(cur)
            for yc in ROW_Y:
                row = {'nama': read_text(img, 115, 440, yc), 'pos': read_pos(img, yc), 'ragu': []}
                for c in LAYAR1:
                    row[c], m = read_digits(img, h[c], yc)
                    if m < 0.02:
                        row['ragu'].append(c)
                cur['rows'].append(row)
        elif cur is not None:
            cur['files'].append(f)
            if k in (2, 3):
                for ri, yc in enumerate(ROW_Y):
                    row = cur['rows'][ri]
                    for c in (LAYAR2 if k == 2 else LAYAR3):
                        row[c], m = read_digits(img, h[c], yc)
                        if m < 0.02:
                            row['ragu'].append(c)
        print(f'  {os.path.basename(f)}: layar {k}')
    # Kelompok tanpa layar 2 dan 3 tidak lengkap atributnya, jadi tidak dipakai.
    return [g for g in kelompok if len(g['files']) >= 3]


def main():
    files = sorted(glob.glob(os.path.join(FOLDER_SS, '*.png')))
    if not files:
        sys.exit(f'Tidak ada file .png di {FOLDER_SS}')
    print(f'Membaca {len(files)} tangkapan layar dari {FOLDER_SS}')
    kelompok = baca_semua(files)

    data, sudah = [], set()
    for g in kelompok:
        for r in g['rows']:
            if r['pos'] not in ('PG', 'C'):
                continue
            nama = bersihkan_nama(r['nama'])
            if not nama:
                nama = KOREKSI_KOSONG.get((g['tim'], r['pos'], r['RATING']), '')
                if not nama:
                    print(f'  PERIKSA: nama tidak terbaca di {g["tim"]} ({r["pos"]}, OVR {r["RATING"]})')
            if r['nama'] != nama:
                print(f'  nama dibersihkan: {r["nama"]!r} -> {nama!r}')
            if r['ragu']:
                print(f'  PERIKSA: bacaan meragukan untuk {nama} pada kolom {", ".join(r["ragu"])}')
            if (nama, g['tim']) in sudah:
                continue
            kurang = [c for c in LAYAR1 + LAYAR2 + LAYAR3 if r.get(c) is None]
            if kurang:
                print(f'  PERIKSA: {nama} ({g["tim"]}) tidak punya nilai untuk {", ".join(kurang)}, dilewati')
                continue
            sudah.add((nama, g['tim']))
            data.append({'Nama': nama, 'Tim': g['tim'], 'Posisi': r['pos'],
                         **{NAMA_KOLOM[c]: r[c] for c in LAYAR1 + LAYAR2 + LAYAR3}})

    kolom = ['Nama', 'Tim', 'Posisi'] + [NAMA_KOLOM[c] for c in LAYAR1 + LAYAR2 + LAYAR3]
    with open(FILE_HASIL, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=kolom)
        w.writeheader()
        w.writerows(data)
    n_pg = sum(d['Posisi'] == 'PG' for d in data)
    print(f'\nTersimpan {len(data)} pemain ({n_pg} PG, {len(data) - n_pg} C) di {FILE_HASIL}')

    # Bandingkan dengan data yang dipakai di makalah.
    if os.path.exists(FILE_ACUAN):
        with open(FILE_ACUAN, newline='', encoding='utf-8') as f:
            acuan = {(r['Nama'], r['Tim']): r for r in csv.DictReader(f)}
        beda = 0
        for d in data:
            a = acuan.get((d['Nama'], d['Tim']))
            if a is None:
                print(f'  tidak ada di data makalah: {d["Nama"]} ({d["Tim"]})')
                beda += 1
                continue
            for k in kolom[2:]:
                if str(d[k]) != a[k]:
                    print(f'  beda: {d["Nama"]} kolom {k}: terbaca {d[k]}, di data makalah {a[k]}')
                    beda += 1
        # Hanya pemain yang terbaca yang dibandingkan, sehingga folder berisi sebagian tim juga bisa dicek.
        if beda == 0:
            print(f'Semua {len(data)} pemain yang terbaca sama persis dengan data makalah.')
        else:
            print(f'Ada {beda} perbedaan dengan data makalah.')


if __name__ == '__main__':
    main()
