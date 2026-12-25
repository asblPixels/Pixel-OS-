"""Boutons et bords des fenêtres (thème xfwm4), dessinés en grand puis réduits pour des traits lisses.
uv run --with pillow bureau/sources/fenetres.py"""
from pathlib import Path
from PIL import Image, ImageDraw

SORTIE = Path(__file__).parents[1] / "partage/themes/Pixel-OS/xfwm4"
FOND, H, L, K = "#F3F5F8", 42, 36, 8  # couleur des fenêtres, hauteur de la barre, largeur d'un bouton, échelle


def bouton(nom, etat, rond, trait):
    i = Image.new("RGB", (L * K, H * K), FOND)
    d = ImageDraw.Draw(i)
    x, y = L * K // 2, H * K // 2
    r = 14 * K
    if rond:
        d.ellipse((x - r, y - r, x + r, y + r), fill=rond)
    e, b = round(1.7 * K), 4.6 * K

    def ligne(*points):
        d.line(points, fill=trait, width=e, joint="curve")
        for px, py in (points[0], points[-1]):
            d.ellipse((px - e / 2, py - e / 2, px + e / 2, py + e / 2), fill=trait)

    if nom == "close":
        ligne((x - b, y - b), (x + b, y + b))
        ligne((x - b, y + b), (x + b, y - b))
    elif nom == "hide":
        ligne((x - b, y), (x + b, y))
    elif nom == "maximize":
        d.rounded_rectangle((x - b, y - b, x + b, y + b), radius=2 * K, outline=trait, width=e)
    else:  # fenêtre agrandie : deux carrés
        p = 1.8 * K
        d.rounded_rectangle((x - b + p, y - b - p / 2, x + b + p / 2, y + b - p), radius=2 * K, outline=trait, width=e)
        d.rounded_rectangle((x - b - p / 2, y - b + p, x + b - p, y + b + p / 2), radius=2 * K, fill=rond or FOND, outline=trait, width=e)
    i.resize((L, H), Image.LANCZOS).save(SORTIE / f"{nom}-{etat}.png")


for nom in ("close", "hide", "maximize", "maximize-toggled"):
    bouton(nom, "active", "#E3E8ED", "#2A323C")
    bouton(nom, "inactive", None, "#8B96A2")
    survol, appui = ("#EF6F6C", "#D9534F") if nom == "close" else ("#8CE5D5", "#5CCDB9")
    bouton(nom, "prelight", survol, "#FFFFFF" if nom == "close" else "#2A323C")
    bouton(nom, "pressed", appui, "#FFFFFF" if nom == "close" else "#2A323C")
for etat in ("active", "inactive"):
    for nom, taille in {**{f"title-{n}": (8, H) for n in range(1, 6)}, "top-left": (12, H), "top-right": (8, H),
                        "left": (3, 8), "right": (3, 8), "bottom": (8, 4), "bottom-left": (12, 4), "bottom-right": (12, 4)}.items():
        Image.new("RGB", taille, FOND).save(SORTIE / f"{nom}-{etat}.png")
