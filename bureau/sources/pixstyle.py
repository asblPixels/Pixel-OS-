"""Les trois fonds de Pixstyle : des nappes de soie superposées. python3 pixstyle.py (il faut numpy et Pillow). Les flous : fonds.py."""
import pathlib
import numpy as np
from PIL import Image

SORTIE = pathlib.Path(__file__).resolve().parent.parent / "partage/pixel-os/fonds"
L, H = 2560, 1440
y, x = (np.mgrid[0:H, 0:L].astype(np.float32) + 0.5) / H


def teinte(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def rampe(t, c):
    c, t = np.stack([teinte(h) for h in c]), np.clip(t, 0, 1) * (len(c) - 1)
    i = np.minimum(t.astype(int), len(c) - 2)
    f = (t - i)[..., None]
    f = f * f * (3 - 2 * f)
    return c[i] * (1 - f) + c[i + 1] * f


def soie(nom, couleurs, profond, clair, angle, phase, lumiere, ombre):
    a = np.deg2rad(angle)
    u, v = x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a)
    w = u + 0.30 * np.sin(1.5 * v + phase) + 0.07 * np.sin(3.4 * v - 1.1 * u + phase * 2)
    img = rampe(0.5 + 0.5 * np.sin(w * 1.5 + v * 1.1 + phase), couleurs)
    for k, (place, d) in enumerate(((0.18, 0), (0.52, 0.9), (0.86, 1.9), (1.2, 2.7))):
        bord = w - (place + 0.11 * np.sin(2.1 * v + d + phase) + 0.16 * v * np.sin(d))
        dessus = 1 / (1 + np.exp(-np.clip(bord / 0.0016, -60, 60)))  # une arête nette
        om = (ombre * np.exp(-np.clip(-bord, 0, None) / 0.10) * (1 - dessus))[..., None]  # l'ombre portée sur la nappe du dessous
        img = img * (1 - om) + teinte(profond) * om
        dans = np.clip(bord, 0, None)
        m = np.clip(lumiere * (np.exp(-dans / 0.045) + 0.8 * np.exp(-dans / 0.0035)), 0, 1)[..., None]
        nappe = rampe(0.5 + 0.5 * np.sin(w * 2 - v * 0.8 + phase + 1.1 * (k + 1)), couleurs) * (1 - m) + teinte(clair) * m
        creux = (ombre * 0.55 * np.clip(bord / 0.55, 0, 1) ** 1.5)[..., None]
        nappe = nappe * (1 - creux) + teinte(profond) * creux
        img = img * (1 - dessus[..., None]) + nappe * dessus[..., None]
    img += np.random.default_rng(3).normal(0, 1.2, img.shape[:2])[..., None]  # un grain invisible, contre les bandes
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(SORTIE / f"{nom}.jpg", quality=90, optimize=True)


soie("Givre", ["#eef4f8", "#d3e8ee", "#a9dcd9", "#bfd2ee", "#e4e6f5"], "#7fa3bd", "#ffffff", 32, 0.5, 0.62, 0.50)
soie("Obsidienne", ["#070b10", "#0b1a22", "#0f3a3e", "#0c1a28", "#080d13"], "#010203", "#4fe0cb", -24, 2.3, 0.26, 0.85)
soie("Prisme", ["#1c3a9c", "#2b7fe0", "#2cc4bb", "#6d5ce6", "#c86fc0"], "#0d1244", "#dff6ff", 40, 1.1, 0.36, 0.62)
