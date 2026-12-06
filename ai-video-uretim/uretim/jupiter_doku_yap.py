"""Prosedürel (özgün) Jüpiter bant dokusu: public/doku/jupiter_prosedurel_2048.jpg.
Canlandırmadır (GORSEL): bant enlemleri ve renkleri genel görünüme göre elle seçildi; ölçüm değildir.
Büyük Kırmızı Leke ~22°G'de bir oval olarak çizilir. Yalnızca numpy + Pillow."""
import os
import numpy as np
from PIL import Image

G, Y = 2048, 1024
rng = np.random.default_rng(7)
lat = np.linspace(90, -90, Y)[:, None] * np.ones((1, G))
lon = np.linspace(-180, 180, G, endpoint=False)[None, :] * np.ones((Y, 1))


def gurultu(olcek_x, olcek_y, oktav=5, tohum=0):
    r = np.random.default_rng(tohum); top = np.zeros((Y, G)); a = 1.0
    for o in range(oktav):
        nx, ny = int(olcek_x * 2 ** o), int(olcek_y * 2 ** o)
        k = r.standard_normal((ny + 1, nx + 1)); k[:, -1] = k[:, 0]
        yi = np.linspace(0, ny, Y); xi = np.linspace(0, nx, G, endpoint=False)
        y0 = np.floor(yi).astype(int).clip(0, ny - 1); x0 = np.floor(xi).astype(int)
        fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a00 = k[y0][:, x0]; a01 = k[y0][:, x0 + 1]; a10 = k[y0 + 1][:, x0]; a11 = k[y0 + 1][:, x0 + 1]
        top += a * ((a00 * (1 - fx) + a01 * fx) * (1 - fy) + (a10 * (1 - fx) + a11 * fx) * fy)
        a *= 0.5
    return top


# Enlemi türbülansla büz: bant kenarları dalgalı görünsün
cozme = gurultu(24, 40, 5, 1) * 1.6 + gurultu(6, 12, 3, 2) * 0.8
le = lat + cozme
# Bantlar (canlandırma): (enlem üst, enlem alt, renk)
krem = np.array([233, 221, 196]); kahve = np.array([176, 128, 92]); koyu = np.array([139, 98, 72])
acik = np.array([244, 236, 218]); turuncu = np.array([206, 152, 104]); kutup = np.array([170, 152, 130])
BANT = [(90, 48, kutup), (48, 38, turuncu), (38, 30, krem), (30, 24, kahve), (24, 18, acik), (18, 8, koyu),
        (8, -6, krem), (-6, -18, koyu), (-18, -28, acik), (-28, -34, kahve), (-34, -44, krem), (-44, -90, kutup)]
img = np.zeros((Y, G, 3))
for ust, alt, renk in BANT:
    w = 1 / (1 + np.exp(-(ust - le) / 1.2)) * 1 / (1 + np.exp(-(le - alt) / 1.2))
    img += w[..., None] * renk[None, None, :]
# İnce doku ve akış çizgileri
ince = gurultu(30, 60, 3, 3)
img *= (1 + 0.025 * ince)[..., None]
cizgi = np.sin((le * 4.0 + gurultu(40, 30, 3, 4) * 3.0)) * 0.045
img *= (1 + cizgi)[..., None]
# Kutuplara doğru kararma ve hafif mavi-gri
kk = np.clip((np.abs(lat) - 50) / 40, 0, 1)
img = img * (1 - 0.35 * kk[..., None]) + np.array([120, 112, 108]) * (0.25 * kk[..., None])
# Büyük Kırmızı Leke (canlandırma): 22°G, boylam 40°, ~ 16° × 10°
dx = (lon - 40) / 12.0; dy = (lat + 22) / 6.0
r = np.sqrt(dx ** 2 + dy ** 2) + 0.15 * gurultu(30, 30, 3, 5)
leke = np.clip(1.2 - r, 0, 1) ** 0.8
spiral = 0.08 * np.sin(6 * np.arctan2(dy, dx) + 10 * r)
img = img * (1 - leke[..., None]) + (np.array([196, 98, 66]) * (1 + spiral)[..., None]) * leke[..., None]
img[:4] = img[4]; img[-4:] = img[-5]
img = np.clip(img, 0, 255).astype(np.uint8)
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
yol = os.path.join(kok, "public", "doku", "jupiter_prosedurel_2048.jpg")
Image.fromarray(img).save(yol, quality=90)
print(yol, os.path.getsize(yol))
