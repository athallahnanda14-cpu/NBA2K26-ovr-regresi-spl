"""Analisis bobot atribut terhadap Overall Rating (OVR) pemain NBA 2K26.

Model: OVR = b0 + b1*x1 + ... + b12*x12
Bobot dicari dengan regresi linier. Persamaan normal (A^T A) b = A^T y
diselesaikan dengan eliminasi Gauss (pivoting sebagian) yang ditulis sendiri,
lalu dicocokkan dengan numpy.linalg.lstsq.

Pemakaian (dari folder utama repositori): python src/regresi_nba2k26.py [file_csv]
Tanpa argumen, program membaca data/data_nba2k26_pg_c.csv.
"""
import csv
import os
import sys

import numpy as np

ATRIBUT = ["Driving Layup", "Close Shot", "Mid-Range Shot", "Three-Point Shot",
           "Ball Handle", "Pass Accuracy", "Interior Defense", "Perimeter Defense",
           "Block", "Defensive Rebound", "Speed", "Strength"]


def eliminasi_gauss(M, b):
    """Selesaikan M x = b dengan eliminasi Gauss + pivoting sebagian + substitusi mundur."""
    n = len(b)
    aug = np.hstack([M.astype(float), b.reshape(-1, 1).astype(float)])
    for k in range(n):
        p = k + int(np.argmax(np.abs(aug[k:, k])))
        if abs(aug[p, k]) < 1e-12:
            raise ValueError("Matriks singular: SPL tidak memiliki solusi tunggal")
        aug[[k, p]] = aug[[p, k]]
        for i in range(k + 1, n):
            aug[i] -= aug[i, k] / aug[k, k] * aug[k]
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (aug[i, -1] - aug[i, i + 1:n] @ x[i + 1:]) / aug[i, i]
    return x


def matriks_desain(X):
    return np.hstack([np.ones((X.shape[0], 1)), X])


def latih(X, y):
    A = matriks_desain(X)
    return eliminasi_gauss(A.T @ A, A.T @ y)


def baca_data(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows


def analisis(nama, rows):
    X = np.array([[float(r[a]) for a in ATRIBUT] for r in rows])
    y = np.array([float(r["OVR"]) for r in rows])
    n, p = X.shape
    A = matriks_desain(X)
    AtA = A.T @ A

    beta = latih(X, y)
    beta_np = np.linalg.lstsq(A, y, rcond=None)[0]
    pred = A @ beta
    galat = pred - y
    mae = np.mean(np.abs(galat))
    rms = np.sqrt(np.mean(galat ** 2))
    r2 = 1 - np.sum(galat ** 2) / np.sum((y - y.mean()) ** 2)

    # leave-one-out: setiap pemain ditebak oleh model yang dilatih tanpa dirinya
    loo = np.array([matriks_desain(X[i:i + 1]) @ latih(np.delete(X, i, 0), np.delete(y, i)) for i in range(n)]).ravel()
    mae_loo = np.mean(np.abs(loo - y))
    rms_loo = np.sqrt(np.mean((loo - y) ** 2))

    hasil = {
        "nama": nama, "n": n, "beta": beta, "selisih_numpy": np.max(np.abs(beta - beta_np)),
        "mae": mae, "rms": rms, "r2": r2, "mae_loo": mae_loo, "rms_loo": rms_loo, "maks_loo": np.max(np.abs(loo - y)),
        "cond": np.linalg.cond(AtA), "pred": pred, "loo": loo, "y": y, "rows": rows,
        "ovr_min": y.min(), "ovr_maks": y.max(),
    }
    return hasil


def cetak(h):
    print(f"\n=== {h['nama']} (n = {h['n']}, OVR {h['ovr_min']:.0f}-{h['ovr_maks']:.0f}) ===")
    print(f"Ukuran SPL awal       : {h['n']} persamaan, {len(ATRIBUT) + 1} variabel")
    print(f"Ukuran persamaan normal: {len(ATRIBUT) + 1} x {len(ATRIBUT) + 1}")
    print(f"Bilangan kondisi A^T A : {h['cond']:.3e}")
    print(f"Selisih maks dgn NumPy : {h['selisih_numpy']:.2e}")
    print(f"MAE (data latih)       : {h['mae']:.3f}")
    print(f"R^2                    : {h['r2']:.4f}")
    print(f"E_RMS (data latih)     : {h['rms']:.3f}")
    print(f"MAE leave-one-out      : {h['mae_loo']:.3f} (galat maks {h['maks_loo']:.2f})")
    print(f"E_RMS leave-one-out    : {h['rms_loo']:.3f}")
    print(f"Konstanta b0           : {h['beta'][0]:.3f}")
    urut = np.argsort(-h['beta'][1:])
    for i in urut:
        print(f"  {ATRIBUT[i]:18s} {h['beta'][i + 1]:+.4f}")
    res = h['loo'] - h['y']
    print("Galat leave-one-out terbesar:")
    for i in np.argsort(-np.abs(res))[:5]:
        r = h['rows'][i]
        print(f"  {r['Nama']:22s} {r['Tim']:24s} OVR {h['y'][i]:.0f}  tebakan {h['loo'][i]:.2f}  galat {res[i]:+.2f}")


if __name__ == "__main__":
    bawaan = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "data_nba2k26_pg_c.csv")
    data = baca_data(sys.argv[1] if len(sys.argv) > 1 else bawaan)
    hasil = [analisis("Point Guard (PG)", [r for r in data if r["Posisi"] == "PG"]),
             analisis("Center (C)", [r for r in data if r["Posisi"] == "C"]),
             analisis("Gabungan PG + C", data)]
    for h in hasil:
        cetak(h)
