"""Membuat Gambar 1 makalah: OVR tebakan leave-one-out dibandingkan OVR sebenarnya."""
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from regresi_nba2k26 import baca_data, analisis

FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'Liberation Serif', 'DejaVu Serif']
plt.rcParams['font.size'] = 7.5
data = baca_data(os.path.join(FOLDER, 'data', 'data_nba2k26_pg_c.csv'))
panel = [analisis('(a) Point Guard', [r for r in data if r['Posisi'] == 'PG']),
         analisis('(b) Center', [r for r in data if r['Posisi'] == 'C'])]
fig, axes = plt.subplots(1, 2, figsize=(3.35, 1.95), sharey=True)
for ax, h in zip(axes, panel):
    ax.plot([65, 100], [65, 100], color='#9c9c9c', lw=0.8, zorder=1)
    ax.scatter(h['y'], h['loo'], s=11, color='#257de0', edgecolor='white', linewidth=0.5, zorder=2)
    ax.set_title(h['nama'], fontsize=7.5, pad=3)
    ax.set_xlim(65, 100); ax.set_ylim(65, 100); ax.set_aspect('equal')
    ax.set_xticks([70, 80, 90, 100]); ax.set_yticks([70, 80, 90, 100])
    ax.set_xlabel('OVR sebenarnya', labelpad=1.5)
    ax.grid(color='#e6e6e6', lw=0.5); ax.set_axisbelow(True)
    ax.tick_params(length=2, pad=1.5)
    for s in ['top', 'right']: ax.spines[s].set_visible(False)
    for s in ['left', 'bottom']: ax.spines[s].set_linewidth(0.6)
axes[0].set_ylabel('OVR tebakan (LOO)', labelpad=1.5)
fig.tight_layout(pad=0.3, w_pad=0.6)
fig.savefig(os.path.join(FOLDER, 'hasil', 'gambar_1_kolom.png'), dpi=400)
print('Tersimpan di hasil/gambar_1_kolom.png')
