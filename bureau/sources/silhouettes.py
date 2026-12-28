"""Pix et Pixelle détourés, en PNG transparents, pour les scènes 3D de studio.py.
Usage : CHROMIUM=chemin python3 bureau/sources/silhouettes.py DOSSIER"""
import os, subprocess, sys, tempfile
from pathlib import Path
import colorsys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fonds import FILTRES, bo, fo, ici, ov, tr
from famille import BOURGMESTRE, CANNE, burger, gobelet, grospix
from pantin import pantin


def panda(d):
    """Le costume de panda roux : capuche, bavoir sombre et queue rayée. Le visage et l'anneau restent visibles."""
    roux, creme, brun = "#D05A28", "#FFF0DC", "#4A251B"
    oreilles = ici(0, 0, "".join(fo(f"M{c * 60} 48 C{c * 70} -34 {c * 128} -62 {c * 158} -38 C{c * 182} -6 {c * 168} 62 {c * 138} 96Z", roux) + fo(f"M{c * 88} 46 C{c * 94} -8 {c * 126} -30 {c * 144} -18 C{c * 158} 4 {c * 148} 44 {c * 130} 70Z", creme) + fo(f"M{c * 104} 46 C{c * 108} 14 {c * 124} 0 {c * 134} 6 C{c * 142} 18 {c * 136} 42 {c * 126} 58Z", brun) for c in (-1, 1)))
    oreilles = f'<g transform="translate(0 78) scale(1.06 .74) translate(0 -78)">{oreilles}</g>'
    trou = "M-150 200 C-152 110 -100 88 0 88 C100 88 152 110 150 200 C150 276 100 302 0 302 C-100 302 -150 276 -150 200Z"
    capuche = (f'<path fill-rule="evenodd" d="M-178 196 C-188 -14 188 -14 178 196 C178 306 100 334 0 334 C-100 334 -178 306 -178 196Z {trou}" fill="{roux}"/>'
               + "".join(ov(c * 66, 62, 27, 13, creme) + fo(f"M{c * 152} 214 C{c * 150} 268 {c * 118} 298 {c * 70} 303 L{c * 84} 324 C{c * 140} 314 {c * 176} 282 {c * 178} 206Z", creme) for c in (-1, 1)) )
    queue = "M56 474 C176 560 292 500 262 372 C250 318 214 300 204 262"
    dos = tr(queue, "#8F3A1A", 92) + tr(queue, roux, 84) + f'<path d="{queue}" fill="none" stroke="{creme}" stroke-width="84" stroke-dasharray="26 40" stroke-dashoffset="-34" opacity=".95"/>' + ov(203, 262, 41, 41, brun)
    if d < 0: dos = f'<g transform="scale(-1 1)">{dos}</g>'
    return dict(dos=dos, chapeau=oreilles + capuche, habits=bo(-130, 300, 260, 240, roux) + fo("M-70 500 C-90 420 -50 432 0 432 C50 432 90 420 70 500Z", brun))


BAMBOU = tr("M0 90 L8 -170", "#5E9E3E", 17) + tr("M-3 10 h13 M1 -70 h13", "#3F7A2B", 6) + "".join(ici(6, y, fo("M0 0 C30 -34 74 -34 96 -14 C66 8 28 14 0 0Z", c), 1, a) for y, a, c in ((-60, -20, "#7CC251"), (-110, 200, "#69B044"), (-160, -40, "#8FD663"), (-166, 220, "#7CC251")))
OU = dict(g=dict(main="ouverte"), d=dict(angle=-14))
QUI = {
    "grospix": grospix(g=dict(main="ouverte", angle=-12), d=dict(angle=6, objet=CANNE)),
    "grospix-journal": grospix(g=dict(angle=-22), d=dict(angle=6, objet=CANNE), rire=True),
    "pix-burger": dict(g=dict(main="ouverte"), d=dict(angle=64, objet=burger(1.05)), rire=True), "pixelle-boisson": dict(qui="pixelle", g=dict(angle=64, objet=gobelet("#FF8FB8")), d=dict(main="ouverte"), tete=-3),
    "bourgmestre": BOURGMESTRE,
    "pix": dict(rire=True, **OU), "pix-calme": dict(g=dict(angle=-14), d=dict(main="ouverte", angle=-10), tete=3),
    "pix-bras": dict(g=dict(main="ouverte", angle=-24), d=dict(main="ouverte", angle=-24), rire=True),
    "pixelle": dict(qui="pixelle", g=dict(angle=-14), d=dict(main="ouverte"), rire=True), "pixelle-calme": dict(qui="pixelle", g=dict(main="ouverte", angle=-20), d=dict(angle=-14), tete=-3),
    "manneken": dict(g=dict(angle=-14), d=dict(angle=-62), rire=True, tete=-5, tour=-3),
    "panda-pix": dict(g=dict(main="ouverte"), d=dict(angle=66, objet=ici(0, 0, BAMBOU, .9, 10)), rire=True, **panda(-1)),
    "panda-pixelle": dict(qui="pixelle", noeud=False, g=dict(angle=-58), d=dict(main="ouverte", angle=-6), tete=-4, **panda(1)),
}

def pelage(plat, graine=1, long=30, dense=150000):
    """Une couche d'habits à plat devient fourrure : des poils posés un à un, couchés vers l'extérieur et le bas, éclairés d'en haut à gauche."""
    r, k = random.Random(graine), 2
    a = np.asarray(plat); plein = a[..., 3] > 128
    if not plein.any(): return plat
    ys, xs = np.nonzero(plein)
    # Le volume : plus on est loin du bord, plus la surface fait face. Sa pente donne la lumière.
    masque = Image.fromarray((plein * 255).astype("uint8"))
    haut = sum(np.asarray(masque.filter(ImageFilter.GaussianBlur(f)), float) / 255 for f in (10, 26, 60)) / 3
    gy, gx = np.gradient(haut)
    n = np.hypot(gx, gy) + 1e-6
    toile = Image.new("RGBA", (plat.width * k, plat.height * k)); d = ImageDraw.Draw(toile)
    base = plat.filter(ImageFilter.MinFilter(5)).resize(toile.size); toile.alpha_composite(base)
    pris = np.random.default_rng(graine).integers(0, len(ys), min(dense, len(ys) // 2))
    pris = pris[np.argsort(-ys[pris] + np.random.default_rng(2).uniform(-70, 70, len(pris)))]  # du bas vers le haut : chaque mèche recouvre la suivante
    for j in pris:
        x, y = int(xs[j]), int(ys[j]); pente = min(1, n[y, x] * 60)
        ang = math.atan2(-gy[y, x] / n[y, x] * pente + .75, -gx[y, x] / n[y, x] * pente) + r.gauss(0, .24)
        l = long * r.uniform(.55, 1.15); larg = r.uniform(1.1, 2.3)
        jour = .80 + 16 * float(gx[y, x] * .55 + gy[y, x] * .85) + r.uniform(-.13, .13) + .10 * float(haut[y, x])
        c = tuple(max(0, min(255, round(v * max(.42, min(1.22, jour)) + (14 if jour > 1.02 else 0)))) for v in a[y, x, :3])
        bx, by = x + l * .5 * math.cos(ang), y + l * .5 * math.sin(ang); ang2 = ang + r.uniform(-.35, .35)
        fx, fy = bx + l * .5 * math.cos(ang2), by + l * .5 * math.sin(ang2); nx, ny = -math.sin(ang) * larg, math.cos(ang) * larg
        d.polygon([((x + nx) * k, (y + ny) * k), ((bx + nx * .8) * k, (by + ny * .8) * k), (fx * k, fy * k), ((bx - nx * .8) * k, (by - ny * .8) * k), ((x - nx) * k, (y - ny) * k)], fill=c + (255,))
    return toile.resize(plat.size, Image.LANCZOS)


def photo(ou, **k):
    with tempfile.TemporaryDirectory() as t:
        page = Path(t, "p.html")
        page.write_text(f'<style>*{{margin:0;background:transparent}}</style><svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1400"><defs>{FILTRES}</defs>{pantin(750, 1330, 1120, ombre=0, **k)}</svg>', "utf-8")
        subprocess.run([os.environ.get("CHROMIUM", "chromium"), "--headless", "--no-sandbox", "--hide-scrollbars", "--default-background-color=00000000", "--window-size=1500,1400",
                        f"--user-data-dir={t}/x", f"--screenshot={ou}", page.as_uri()], check=True, capture_output=True, timeout=60)
    return Image.open(ou).convert("RGBA").crop((0, 0, 1500, 1330))  # mêmes bords pour toutes : l'échelle reste la même


if __name__ == "__main__":
    ou = Path(sys.argv[1]); ou.mkdir(exist_ok=True)
    for nom, k in QUI.items():
        if len(sys.argv) > 2 and nom not in sys.argv[2:]: continue
        f = ou / f"{nom}.png"
        if not nom.startswith("panda"): photo(f, **k).save(f); continue
        i = Image.new("RGBA", (1500, 1330))
        for n, c in enumerate(("dos", "corps", "habits", "bras")):
            p = photo(f, couche=c, **k)
            if c in ("dos", "habits"):
                p = pelage(p, n + 1, 44 if c == "dos" else 30)
                ombre = Image.new("RGBA", p.size, (30, 8, 0, 0)); ombre.putalpha(p.getchannel("A").filter(ImageFilter.GaussianBlur(12)).point(lambda a: round(a * .45)))
                if c == "habits": ombre.putalpha(Image.fromarray(np.minimum(np.asarray(ombre.getchannel("A")), np.asarray(i.getchannel("A")))))
                i.alpha_composite(ombre if c == "habits" else Image.new("RGBA", p.size))
            i.alpha_composite(p)
        i.save(f)
