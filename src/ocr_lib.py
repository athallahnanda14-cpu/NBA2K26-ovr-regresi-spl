"""Fungsi pembaca tangkapan layar Roster Viewer (Detailed) NBA 2K26.

Koordinat di file ini disesuaikan dengan tangkapan layar berukuran 2559 x 1599 piksel.
"""
import os
import pickle
import re
import shutil

import cv2
import numpy as np
import pytesseract

FOLDER_MODEL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'model')

# Di Windows, pytesseract perlu tahu letak tesseract.exe jika belum ada di PATH.
if shutil.which('tesseract') is None:
    for p in (r'C:\Program Files\Tesseract-OCR\tesseract.exe', r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe'):
        if os.path.exists(p):
            pytesseract.pytesseract.tesseract_cmd = p
            break

# Urutan kolom pada tampilan Detailed, dipakai untuk menaksir letak kolom yang judulnya gagal dibaca.
ORDER = ["POS", "AGE", "RATING", "LAYUP", "STDNK", "DUNK", "CLOSE", "MID", "3PT", "FT", "PHOOK", "PFADE", "POSTC", "FOUL",
         "SHOTIQ", "BALL", "SPD/BALL", "HANDS", "PASS", "PASSIQ", "VISION", "OFFCON", "IDEF", "PDEF", "STEAL", "BLOCK", "OREB",
         "DREB", "HELPDIQ", "PASSPER", "DEFCON", "SPEED", "AGLTY", "STR", "VERT", "STAM", "INTNGBL", "HUSTLE", "DUR", "POT"]

# Posisi tegak (y) pusat sembilan baris pemain pada tabel.
ROW_Y = [int(844 + 60.3 * i) for i in range(9)]


def load(f):
    # cv2.imread tidak dapat membuka path berisi karakter non-ASCII di Windows, jadi baca lewat numpy.
    return cv2.imdecode(np.fromfile(f, dtype=np.uint8), cv2.IMREAD_COLOR)


def prep(gambar, scale=3):
    """Ubah potongan gambar menjadi teks hitam di atas latar putih untuk Tesseract."""
    g = cv2.cvtColor(gambar, cv2.COLOR_BGR2GRAY)
    g = cv2.resize(g, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    if np.median(g) > 120:      # sel bersorot kuning: teks gelap
        b = np.where(g < 110, 0, 255).astype(np.uint8)
    else:                       # latar gelap: teks putih
        b = np.where(g > 150, 0, 255).astype(np.uint8)
    return cv2.copyMakeBorder(b, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)


def team_name(img):
    strip = img[190:250, 150:1000]
    return pytesseract.image_to_string(prep(strip, 2), config='--psm 7').strip()


def header_left(img, y0=750, y1=810):
    """Kembalikan {judul kolom: posisi x tepi kiri} dari baris judul tabel."""
    strip = img[y0:y1, 100:2470]
    d = pytesseract.image_to_data(prep(strip, 2), config='--psm 6', output_type=pytesseract.Output.DICT)
    bersih = [re.sub(r'[^A-Z0-9/]', '', s.strip().upper()) for s in d['text']]
    out = {}
    for t, x in zip(bersih, d['left']):
        if t in ORDER and t not in out:
            out[t] = (x - 20) / 2 + 100
    if 'APOS' in bersih:
        i = bersih.index('APOS')
        out['POS'] = (d['left'][i] - 20) / 2 + 100 + 25
    # Kolom yang judulnya terlewat ditaksir dari kolom tetangga yang terbaca.
    known = sorted((ORDER.index(k), v) for k, v in out.items())
    for (i1, x1), (i2, x2) in zip(known, known[1:]):
        for j in range(i1 + 1, i2):
            out[ORDER[j]] = x1 + (x2 - x1) * (j - i1) / (i2 - i1)
    nonpos = [(i, x) for i, x in known if ORDER[i] != 'POS']
    if len(nonpos) >= 2:
        sp = np.median([(x2 - x1) / (i2 - i1) for (i1, x1), (i2, x2) in zip(nonpos, nonpos[1:])])
        il, xl = nonpos[-1]
        for j in range(il + 1, len(ORDER)):
            x = xl + sp * (j - il)
            if x < 2400:
                out.setdefault(ORDER[j], x)
        i0, x0 = nonpos[0]
        for j in range(i0 - 1, 0, -1):
            x = x0 - sp * (i0 - j)
            if x > 450:
                out.setdefault(ORDER[j], x)
    return out


def cell(img, x, yc, w=110, h=48):
    return img[yc - h // 2: yc + h // 2, int(x) - 8: int(x) + w]


def read_text(img, x0, x1, yc, h=48):
    c = prep(img[yc - h // 2: yc + h // 2, x0:x1])
    return pytesseract.image_to_string(c, config='--psm 7').strip()


def binar(cellimg):
    g = cv2.cvtColor(cellimg, cv2.COLOR_BGR2GRAY)
    if np.median(g) > 120:
        return (g < 110).astype(np.uint8)
    return (g > 150).astype(np.uint8)


def is_yellow(cellimg):
    return np.median(cv2.cvtColor(cellimg, cv2.COLOR_BGR2GRAY)) > 120


def components(bin_, min_h=18):
    """Cari potongan karakter. Potongan yang menyentuh tepi sel diabaikan karena itu garis sel, bukan angka."""
    n, _, st, _ = cv2.connectedComponentsWithStats(bin_, 8)
    H, W = bin_.shape
    comps = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if x == 0 or y == 0 or x + w >= W or y + h >= H:
            continue
        if h >= min_h and a > 30:
            comps.append((x, y, w, h))
    comps.sort()
    merged = []
    for c in comps:
        if merged and c[0] < merged[-1][0] + merged[-1][2] - 2:
            x0 = min(merged[-1][0], c[0]); y0 = min(merged[-1][1], c[1])
            x1 = max(merged[-1][0] + merged[-1][2], c[0] + c[2]); y1 = max(merged[-1][1] + merged[-1][3], c[1] + c[3])
            merged[-1] = (x0, y0, x1 - x0, y1 - y0)
        else:
            merged.append(c)
    return merged


def glyph2(bin_, c, H=48, W=40):
    """Skalakan satu karakter ke tinggi 48 piksel dengan rasio tetap, lalu taruh di tengah kanvas 48 x 40."""
    x, y, w, h = c
    g = bin_[y:y + h, x:x + w].astype(np.float32)
    nw = max(1, min(W, int(round(w * H / h))))
    g = cv2.resize(g, (nw, H), interpolation=cv2.INTER_AREA)
    canvas = np.zeros((H, W), np.float32)
    off = (W - nw) // 2
    canvas[:, off:off + nw] = g
    return canvas


def _muat(nama):
    with open(os.path.join(FOLDER_MODEL, nama), 'rb') as f:
        d = pickle.load(f)
    return np.array(d['X']), np.array(d['y']), np.array(d['f'])


_KNN = None
def read_digits(img, x, yc, w=90):
    """Baca angka dua digit. Setiap digit dibandingkan dengan contoh berlabel, lalu diambil yang paling mirip.

    Mengembalikan (angka, selisih kemiripan). Selisih kecil berarti bacaan meragukan.
    """
    global _KNN
    if _KNN is None:
        _KNN = _muat('knn.pkl')
    X, y, F = _KNN
    ce = cell(img, x, yc, w)
    m = F == is_yellow(ce)          # contoh latar kuning dan latar gelap dipisah
    X, y = X[m], y[m]
    b = binar(ce)
    cs = components(b)[:2]
    if len(cs) < 2:
        return None, 0.0
    out, margin = '', 1e9
    for c in cs:
        g = glyph2(b, c).ravel()
        d = np.abs(X - g).mean(axis=1)
        order = np.argsort(d)
        best = y[order[0]]
        other = next(d[i] for i in order if y[i] != best)
        margin = min(margin, other - d[order[0]])
        out += best
    return int(out), margin


_LK = None
def read_pos(img, yc):
    """Baca kolom posisi (PG, SG, SF, PF, C)."""
    global _LK
    if _LK is None:
        _LK = _muat('letters.pkl')
    X, y, F = _LK
    ce = img[yc - 24: yc + 24, 435:600]
    m = F == is_yellow(ce)
    X, y = X[m], y[m]
    b = binar(ce)
    cs = components(b)
    if len(cs) == 1:
        return 'C'
    s = ''
    for c in cs[:2]:
        g = glyph2(b, c).ravel()
        s += y[np.argmin(np.abs(X - g).mean(axis=1))]
    return s
