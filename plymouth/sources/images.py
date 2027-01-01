#!/usr/bin/env python3
"""Fabrique les images du thème à partir de pix.png (4 poses).
Besoin : pip install opencv-python-headless numpy pillow. Usage : python3 images.py"""
import pathlib
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ICI = pathlib.Path(__file__).parent
SORTIE = ICI.parent / "pixel-os"
POLICES = ICI.parents[1] / "bureau/partage/fonts/truetype/pixel-os"
CADRE = (515, 35, 630, 615)  # x, y, largeur, hauteur autour de la pose « bras levé »
ECHELLE = 0.8

img = cv2.imread(str(ICI / "pix.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
img[..., :3] *= img[..., 3:]  # alpha prémultiplié : pas de liseré après rotation


def pose(dx):
    """Cadre une pose ; dx = décalage horizontal qui superpose les pieds."""
    x, y, l, h = CADRE
    p = cv2.warpAffine(img, np.float32([[1, 0, -x - dx], [0, 1, -y]]), (l, h))
    p[:, :536 - x] = p[:, 1040 - x:] = 0  # efface les bouts des poses voisines
    return p


def masque(points, dx):
    m = np.zeros((CADRE[3] * 4, CADRE[2] * 4), np.uint8)
    p = (np.float32(points) - (CADRE[0] + dx, CADRE[1])) * 4
    cv2.fillPoly(m, [p.astype(np.int32)], 255)
    return cv2.resize(m, CADRE[2:], interpolation=cv2.INTER_AREA)[..., None] / np.float32(255)


def recale(source, cible, zone):
    """Aligne la tête de source sur celle de cible, mesurée hors du bras."""
    gris = lambda i: cv2.cvtColor(i[..., :3], cv2.COLOR_BGR2GRAY)
    _, m = cv2.findTransformECC(gris(cible), gris(source), np.eye(2, 3, dtype=np.float32),
                                cv2.MOTION_EUCLIDEAN, (3, 300, 1e-6), zone, 5)
    return cv2.warpAffine(source, m, CADRE[2:], flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)


def sur(dessus, dessous):
    return dessus + dessous * (1 - dessus[..., 3:])


def ecrire(nom, i):
    i = cv2.resize(i, None, fx=ECHELLE, fy=ECHELLE, interpolation=cv2.INTER_AREA).clip(0, 1)
    i[..., :3] = (i[..., :3] / np.maximum(i[..., 3:], 1e-3)).clip(0, 1)
    cv2.imwrite(str(SORTIE / f"{nom}.png"), (i * 255).round().astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])


def saluer(nom, dx, bras, coude, angles, visage):
    """Découpe l'avant-bras, rebouche la tête derrière, puis le fait pivoter au coude."""
    base, m = pose(dx), masque(bras, dx)
    zone = np.zeros(CADRE[3:1:-1], np.uint8)
    x, y, l, h = visage
    zone[y:y + h, x:x + l] = 255
    tete = recale(pose(-559), base, zone)
    tete[245:] = 0  # sous la tête, derrière le bras, il n'y a que du vide
    cx, cy = coude[0] - dx - CADRE[0], coude[1] - CADRE[1]
    trou = cv2.dilate(m, np.ones((9, 9)))[..., None]  # emporte aussi le contour du bras
    yy, xx = np.mgrid[:CADRE[3], :CADRE[2]]
    pres = (np.hypot(xx - cx, yy - cy) < 32)[..., None]  # sauf au coude, qui reste en place
    trou = np.where(pres, m, trou)
    avant_bras, corps = base * m, base * (1 - trou) + tete * trou
    joint = np.zeros_like(base)  # rotule sombre : comble le jour ouvert par la rotation
    cv2.ellipse(joint, (cx - 5, cy), (17, 24), 40, 0, 360, (0.16, 0.09, 0.04, 1), -1, cv2.LINE_AA)
    corps = sur(corps, joint)
    for n, a in enumerate(angles):
        r = cv2.getRotationMatrix2D((cx, cy), a, 1)
        ecrire(f"{nom}{n}", sur(cv2.warpAffine(avant_bras, r, CADRE[2:], flags=cv2.INTER_CUBIC).clip(0, 1), corps))


ecrire("repos", pose(1094))
ecrire("leve", pose(-559))
saluer("bonjour", 0,
       [(695, 325), (690, 300), (680, 283), (668, 270), (663, 267), (667, 252), (670, 252), (675, 240),
        (677, 225), (677, 212), (668, 205), (658, 205), (651, 211), (647, 222), (644, 228), (638, 220),
        (634, 206), (629, 190), (626, 176), (590, 170), (520, 190), (520, 380), (664, 366), (675, 352),
        (685, 342), (692, 332)],
       (689, 346), [0, 8], (170, 20, 340, 230))
saluer("coucou", 582,
       [(1274, 322), (1269, 300), (1259, 283), (1246, 273), (1243, 270), (1246, 258), (1251, 250),
        (1255, 238), (1257, 225), (1253, 216), (1245, 213), (1236, 217), (1228, 228), (1224, 236),
        (1217, 228), (1213, 215), (1207, 195), (1197, 182), (1170, 180), (1105, 230), (1105, 385),
        (1243, 368), (1258, 352), (1268, 338)],
       (1269, 348), [-7, -3, 1, 5, 9, 13, 17], (170, 20, 340, 230))


def texte(nom, mots, police, taille, couleur):
    f = ImageFont.truetype(str(POLICES / police), taille)
    i = Image.new("RGBA", (round(f.getlength(mots)) + 8, round(taille * 1.4)), couleur + "00")
    ImageDraw.Draw(i).text((4, 0), mots, font=f, fill=couleur)
    i.save(SORTIE / f"{nom}.png")


# Textes en images : aucune police à embarquer dans le démarrage.
texte("titre", "Pixel OS", "Exo2-SemiBold.ttf", 64, "#F3F6F5")
for nom, mots in {
    "demarre": "Bonjour ! Votre ordinateur démarre",
    "arret": "À bientôt !",
    "maj": "Mise à jour en cours, n’éteignez pas l’ordinateur",
    "installe": "Installation de Pixel OS, n’éteignez pas l’ordinateur",
    "pret": "C’est prêt ! Retirez la clé quand l’ordinateur est éteint, puis rallumez-le",
    "passe": "Mot de passe du disque, puis Entrée",
}.items():
    texte(nom, mots, "Exo2-Medium.ttf", 26, "#C3CCD5")
Image.new("RGB", (14, 14), "#FFFFFF").save(SORTIE / "point.png")
Image.new("RGB", (14, 14), "#2FD3B8").save(SORTIE / "jauge.png")

def degrade(l, h, haut=(69, 82, 97), bas=(33, 40, 48)):
    y = np.linspace(0, 1, h)[:, None, None]
    bruit = np.random.default_rng(1).uniform(-0.5, 0.5, (h, l, 1))  # évite les bandes visibles
    return Image.fromarray((np.float32(haut) * (1 - y) + np.float32(bas) * y + bruit).round().clip(0, 255).astype(np.uint8))


# Menu de la clé USB : Pix, le nom, l'avertissement. Les deux choix s'affichent entre les deux.
menu = degrade(800, 600)
for nom, y, taille in (("coucou3", 20, 0.72), ("titre", 385, 0.75)):
    i = Image.open(SORTIE / f"{nom}.png").convert("RGBA")
    i = i.resize((round(i.width * taille), round(i.height * taille)), Image.LANCZOS)
    menu.paste(i, ((800 - i.width) // 2, y), i)
ecrit = ImageDraw.Draw(menu)
police = ImageFont.truetype(str(POLICES / "Exo2-Medium.ttf"), 18)
ecrit.text((400, 525), "Flèches et Enter pour choisir. Essayer ne modifie rien.", font=police, fill="#F3F6F5", anchor="mm")
ecrit.text((400, 553), "Installer efface tout, sauf si vous gardez Windows : Pix vous le demande.", font=police, fill="#C3CCD5", anchor="mm")
menu.save(ICI.parents[1] / "cle-usb/menu.png", optimize=True)

# Fond du menu qui propose Pixel OS ou Windows. Les deux choix s'affichent sous le nom.
menu = degrade(1280, 800)
for nom, y, taille in (("coucou3", 40, 0.80), ("titre", 440, 0.85)):
    i = Image.open(SORTIE / f"{nom}.png").convert("RGBA")
    i = i.resize((round(i.width * taille), round(i.height * taille)), Image.LANCZOS)
    menu.paste(i, ((1280 - i.width) // 2, y), i)
menu.save(ICI.parents[1] / "maj/menu/choix.png", optimize=True)

# Fond d'écran et de connexion : halos de couleur, quelques pixels arrondis, Pix dans un coin.
k = 2
y, x = np.mgrid[0:1080, 0:1920].astype(np.float32)
image = np.zeros((1080, 1920, 3), np.float32) + (74, 92, 114)
for cx, cy, rayon, force, couleur in ((1500, 760, 620, 0.80, (38, 178, 168)), (250, 1000, 760, 0.75, (74, 84, 160)),
                                      (1900, 60, 620, 0.55, (96, 120, 196)), (520, 80, 620, 0.45, (120, 150, 172)),
                                      (960, 1180, 520, 0.55, (34, 58, 92))):
    halo = force * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / rayon**2)[..., None]
    image = image * (1 - halo) + np.float32(couleur) * halo
image += np.random.default_rng(1).uniform(-1, 1, (1080, 1920, 1))  # évite les bandes visibles
fond = Image.fromarray(image.round().clip(0, 255).astype(np.uint8)).resize((1920 * k, 1080 * k)).convert("RGBA")
pixels = Image.new("RGBA", fond.size)
d = ImageDraw.Draw(pixels)
for x, y, c, couleur in ((150, 560, 250, "#FFFFFF1C"), (530, 438, 92, "#3FE0C6E6"), (430, 560, 120, "#FFFFFF2B"), (300, 330, 200, "#FFFFFF14"),
                         (650, 360, 46, "#3FE0C680"), (150, 840, 90, "#FFFFFF14"), (590, 700, 60, "#FFFFFF22")):
    d.rounded_rectangle([v * k for v in (x, y, x + c, y + c)], radius=c * k // 5, fill=couleur)
fond = Image.alpha_composite(fond, pixels).resize((1920, 1080), Image.LANCZOS)
pix = Image.open(SORTIE / "coucou3.png").convert("RGBA")
fond.paste(pix, (1290, 470), pix)
partage = ICI.parents[1] / "bureau/partage/pixel-os"
fond.convert("RGB").save(partage / "fond.jpg", quality=93, subsampling=0)

verrou = Image.new("RGB", (700, 330), "#2B333D")
pix = pix.resize((round(pix.width * 0.4), round(pix.height * 0.4)), Image.LANCZOS)
verrou.paste(pix, ((700 - pix.width) // 2, 0), pix)
d = ImageDraw.Draw(verrou)
titre = ImageFont.truetype(str(POLICES / "Exo2-SemiBold.ttf"), 40)
d.text((350, 240), "Écran verrouillé", font=titre, fill="#E9EDF1", anchor="mm")
d.text((350, 295), "Tapez votre mot de passe, puis Enter", font=police, fill="#C3CCD5", anchor="mm")
verrou.save(partage / "verrou.png", optimize=True)
