"""Pix articulé : les pièces de son dessin officiel (tête, corps, bras, jambes), découpées aux articulations.
Il bouge et s'habille, mais ses pièces ne sont jamais redessinées. Repère : x = 0 au milieu du corps, y comme dans la planche."""
import base64, colorsys, io
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter

PLANCHE = Image.open(Path(__file__).parents[2] / "plymouth/sources/pix.png").convert("RGBA")
AXE, L, H = 1917, 460, 724  # la pose « calme » de la planche, et la taille d'une pièce
COUDE, HANCHE = (125, 386), (61, 492)
TORSE = "M-78 333 Q-60 318 -42 319 Q0 352 42 319 Q60 318 78 333 Q88 370 104 395 Q110 442 82 470 Q56 482 32 499 Q0 504 -32 499 Q-56 482 -82 470 Q-110 442 -104 395 Q-88 370 -78 333Z"


def coupe(points, axe=AXE):
    """La pièce entourée par ces points de la planche, à bords doux, x ramené autour de l'axe. Les éclats des voisines sont retirés."""
    grand = Image.new("L", (L * 4, H * 4))
    ImageDraw.Draw(grand).polygon([((x - axe + L / 2) * 4, y * 4) for x, y in points], fill=255)
    piece = PLANCHE.crop((axe - L // 2, 0, axe + L // 2, H))
    # Le détourage de la planche laisse un voile très léger autour de lui : on l'enlève.
    net = piece.getchannel("A").point(lambda a: 0 if a < 90 else min(255, round((a - 90) * 1.55)))
    piece.putalpha(ImageChops.multiply(net, grand.resize((L, H), Image.LANCZOS)))
    plein = piece.getchannel("A").point(lambda a: 255 if a > 60 else 0)
    x, y = (round(sum(c) / len(points)) for c in zip(*points))
    ImageDraw.floodfill(plein, (x - axe + L // 2, y), 128)
    garde = plein.point(lambda a: 255 if a == 128 else 0).filter(ImageFilter.MaxFilter(5))
    piece.putalpha(ImageChops.multiply(piece.getchannel("A"), garde))
    return piece


def miroir(i): return i.transpose(Image.FLIP_LEFT_RIGHT)


def uri(i):
    t = io.BytesIO()
    i.save(t, "PNG")
    return f'<image x="{-L / 2}" y="0" width="{L}" height="{H}" href="data:image/png;base64,{base64.b64encode(t.getvalue()).decode()}"/>'


TEINTES = {"pixelle": (109, .62, 1.06), "grospix": (150, .95, 1.1), "violette": (75, .55, 1.0)}  # rotation de la teinte, saturation, clarté


def teint(i, qui):
    """La famille : les mêmes pièces que Pix, seul leur turquoise change. L'écran, les yeux et les articulations restent."""
    tour, sat, clair = TEINTES[qui]
    t, s, v = i.convert("RGB").convert("HSV").split()
    turquoise = t.point(lambda x: 255 if 112 <= x <= 142 else 0)
    vif = ImageChops.multiply(turquoise, s.point(lambda x: min(255, max(0, (x - 50) * 4)))).filter(ImageFilter.GaussianBlur(.6))
    teint = Image.merge("HSV", (t.point(lambda x: (x + tour) % 256), s.point(lambda x: round(x * sat)), v.point(lambda x: min(255, round(x * clair))))).convert("RGB")
    neuf = Image.composite(teint, i.convert("RGB"), vif)
    neuf.putalpha(i.getchannel("A"))
    return neuf


CILS = "".join(f'<path d="M{c * 101} 172 l{c * 15} -13 M{c * 107} 185 l{c * 18} -8 M{c * 92} 161 l{c * 10} -15" stroke="#FFE3F1" stroke-width="6" stroke-linecap="round"/>' for c in (-1, 1))
NOEUD = ('<g transform="translate(92 62) rotate(24)"><path d="M0 0 C-22 -44 -78 -46 -72 0 C-78 46 -22 44 0 0Z M0 0 C22 -44 78 -46 72 0 C78 46 22 44 0 0Z" fill="#FF3D8B"/>'
         '<path d="M-14 -4 L-52 -16 M-14 6 L-50 18 M14 -4 L52 -16 M14 6 L50 18" stroke="#C81E68" stroke-width="5" stroke-linecap="round"/><rect x="-16" y="-18" width="32" height="36" rx="13" fill="#FF7DB2"/></g>')


@lru_cache(None)
def pieces(qui="pix"):
    moitie = coupe([(1905, 316), (1958, 316), (1990, 316), (1998, 324), (2030, 318), (2060, 340), (2066, 364), (2060, 380), (2050, 397), (2034, 407), (2023, 408),
                    (2024, 440), (2012, 466), (1999, 471), (1950, 501), (1905, 505)])
    corps = Image.alpha_composite(miroir(moitie), moitie)
    vrai = coupe([(1845, 316), (1917, 316), (1917, 505), (1884, 501), (1845, 474)])  # son vrai côté gauche, là où le bras ne le cache pas
    fondu = Image.new("L", (L, H))
    ImageDraw.Draw(fondu).rectangle((1862 - AXE + L // 2, 0, L, H), fill=255)
    vrai.putalpha(ImageChops.multiply(vrai.getchannel("A"), fondu.filter(ImageFilter.GaussianBlur(5))))
    corps.alpha_composite(vrai)
    jambe = [(1953, 500), (1999, 466), (2010, 500), (2048, 562), (2076, 600), (2076, 648), (1950, 648), (1918, 622), (1920, 560), (1938, 516)]
    calme = coupe([(1690, 20), (2146, 20), (2146, 270), (2050, 296), (2030, 304), (1990, 316), (1960, 319), (1874, 319), (1844, 316), (1800, 304), (1780, 296), (1690, 270)])
    # Les yeux rieurs viennent de l'écran de l'autre pose, remis droit.
    tourne = PLANCHE.crop((1417 - 300, 0, 1417 + 300, 500)).rotate(8.2, Image.BICUBIC, center=(300, 207))
    ecran = tourne.crop((300 - L // 2, 12, 300 + L // 2, 500))
    rond = Image.new("L", (L, H))
    ImageDraw.Draw(rond).rounded_rectangle((L // 2 - 112, 110, L // 2 + 112, 261), 56, fill=255)
    rire = calme.copy()
    fond = Image.new("RGBA", (L, H))
    fond.paste(ecran, (0, 0))
    rire.paste(fond, (0, 0), rond.filter(ImageFilter.GaussianBlur(5)))
    ouverte = coupe([(695, 316), (703, 326), (707, 340), (702, 354), (690, 366), (680, 370), (664, 364), (640, 364), (594, 318), (590, 300), (570, 272), (545, 252), (545, 226), (563, 220), (566, 193),
                     (592, 188), (598, 176), (618, 174), (629, 187), (633, 206), (637, 219), (645, 228), (647, 214), (655, 205), (668, 204), (677, 213), (676, 232),
                     (671, 246), (671, 252), (664, 262), (665, 267), (682, 282), (695, 304)], 688)
    return {n: uri(i if qui == "pix" else teint(i, qui)) for n, i in {
        "corps": corps, "calme": calme, "rire": rire, "ouverte": miroir(ouverte),
        "poing": coupe([(2051, 369), (2060, 368), (2068, 374), (2130, 420), (2130, 545), (2030, 545), (2030, 466), (2024, 440), (2023, 404), (2025, 396), (2025, 389), (2038, 380)]),
        "jambe_d": coupe(jambe), "jambe_g": coupe([(2 * AXE - x, y) for x, y in jambe])}.items()}


def bras(main="poing", angle=0, objet="", dessus=False, qui="pix"):
    """Un avant-bras : angle > 0 le lève vers l'extérieur. L'objet est dessiné droit, sa prise en (0, 0), sous les doigts (ou dessus)."""
    x, y = (160, 497) if main == "poing" else (125 + 66, 386 - 92)
    tenu = f'<g transform="translate({x} {y}) rotate({angle})">{objet}</g>'
    piece = pieces(qui)[main] if main == "poing" else f'<g transform="translate({COUDE[0]} {COUDE[1] - 347})">{pieces(qui)[main]}</g>'
    return f'<g transform="rotate({-angle} {COUDE[0]} {COUDE[1]})">{piece + tenu if dessus else tenu + piece}</g>'


def pantin(cx, pieds, h=480, g=None, d=None, tete=0, rire=False, jambes=(0, 0), tour=0, habits="", chapeau="", dos="", devant="", ombre=.38, cle="p", qui="pix", noeud=True, couche="tout", large=1):
    """g et d : les réglages de bras(), à gauche et à droite de l'image. habits est limité au torse et laisse voir l'anneau lumineux, chapeau suit la tête."""
    p, e = pieces(qui), h / 616
    voir = lambda *c: couche == "tout" or couche in c  # une seule épaisseur, pour travailler les habits à part
    if qui == "pixelle": chapeau = NOEUD * noeud + chapeau
    s = f'<ellipse cx="{cx}" cy="{pieds - 9}" rx="{h * .29}" ry="{h * .035}" fill="#04101c" opacity="{ombre}" filter="url(#flou8)"/>' if ombre else ""
    hx, hy = HANCHE
    membres = "".join(f'<circle cx="{c * hx}" cy="{hy - 4}" r="21" fill="#10243a"/><g transform="rotate({-c * a} {c * hx} {hy})">{p[n]}</g>' for c, a, n in ((-1, jambes[0], "jambe_g"), (1, jambes[1], "jambe_d")))
    return s + (f'<g transform="translate({cx} {pieds}) rotate({tour}) scale({e}) translate(0 -640)">' + f'{dos if voir("dos") else ""}'
                + (f'<g transform="scale({large} 1)">{membres}</g><ellipse cx="0" cy="322" rx="45" ry="15" fill="#0b1826"/><g transform="scale({large} 1)">{p["corps"]}</g>' if voir("corps") else "") +
                f'<clipPath id="{cle}"><path clip-rule="evenodd" d="{TORSE}M-35 393 a35 35 0 1 0 70 0 a35 35 0 1 0 -70 0Z"/></clipPath><g transform="scale({large} 1)"><g clip-path="url(#{cle})">{habits if voir("habits") else ""}</g></g>'
                f'<g transform="rotate({tete} 0 318)">{p["rire" if rire else "calme"] + CILS * (qui in ("pixelle", "violette")) if voir("corps") else ""}{chapeau if voir("habits") else ""}</g>{devant if voir("habits") else ""}'
                + (f'<g transform="scale(-1 1) translate({(large - 1) * 108} 0)">{bras(**(g or {}), qui=qui)}</g><g transform="translate({(large - 1) * 108} 0)">{bras(**(d or {}), qui=qui)}</g>' if voir("bras") else "") + "</g>")
