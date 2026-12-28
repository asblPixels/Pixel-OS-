#!/usr/bin/env python3
"""Fonds d'écran avec Pix : chaque scène est un dessin SVG, photographié par Chromium en 2560 x 1440.
Usage : CHROMIUM=chemin python3 bureau/sources/fonds.py [scène…]   (besoin : Chromium et pillow)"""
import base64, io, math, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageFilter
import scenes
from pantin import pantin

ICI = Path(__file__).parent
SORTIE = ICI.parent / "partage/pixel-os/fonds"
PLANCHE = Image.open(ICI.parents[1] / "plymouth/sources/pix.png").convert("RGBA")
POSES = {"poing": (40, 490), "salut": (535, 1050), "rire": (1112, 1628), "calme": (1700, 2132)}  # bords x dans la planche
HAUT, BAS = 36, 652


def pix(pose, cx, pieds, h=480, filtre="", tour=0, ombre=.38, devant=""):
    """Pix, les pieds posés en (cx, pieds). devant = accessoires, dans le repère de la planche."""
    x0, x1 = POSES[pose]
    tampon = io.BytesIO()
    PLANCHE.crop((x0, HAUT, x1, BAS)).save(tampon, "PNG")
    e = h / (BAS - HAUT)
    axe = {"poing": 266, "salut": 826, "rire": 1408, "calme": 1916}[pose]
    s = f'<ellipse cx="{cx}" cy="{pieds - 9}" rx="{h * .29}" ry="{h * .035}" fill="#04101c" opacity="{ombre}" filter="url(#flou8)"/>' if ombre else ""
    return s + (f'<g transform="translate({cx} {pieds}) rotate({tour}) scale({e}) translate({-axe} {-(BAS - 12)})">'
                f'<image x="{x0}" y="{HAUT}" width="{x1 - x0}" height="{BAS - HAUT}" style="filter:{filtre or "none"}" '
                f'href="data:image/png;base64,{base64.b64encode(tampon.getvalue()).decode()}"/>{devant}</g>')


def degrade(nom, *arrets, rad=None):
    a = "".join(f'<stop offset="{o}" stop-color="{c[:7]}" stop-opacity="{int(c[7:] or "ff", 16) / 255:.2f}"/>' for o, c in arrets)
    if rad:
        return f'<radialGradient id="{nom}" gradientUnits="userSpaceOnUse" cx="{rad[0]}" cy="{rad[1]}" r="{rad[2]}">{a}</radialGradient>'
    return f'<linearGradient id="{nom}" x1="0" y1="0" x2="0" y2="1">{a}</linearGradient>'


def plein(f):
    return f'<rect width="1920" height="1080" fill="{f}"/>'


def crete(y, amp, graine, couleur, pas=6, rude=.5):
    """Ligne de collines : somme de sinus, d'autant plus rude que rude est grand."""
    r = random.Random(graine)
    ondes = [(amp * rude**k, r.uniform(.8, 1.3) * 2**k * math.pi / 900, r.uniform(0, 6.3)) for k in range(6 if rude > .4 else 3)]
    p = " ".join(f"L{x} {y - sum(a * math.sin(x * f + d) for a, f, d in ondes):.1f}" for x in range(-20, 1960, pas))
    return f'<path d="M-20 1100 {p} L1960 1100Z" fill="{couleur}"/>'


def etoiles(n, graine, bas=1080):
    r = random.Random(graine)
    return "".join(f'<circle cx="{r.uniform(0, 1920):.0f}" cy="{r.uniform(0, bas):.0f}" r="{r.choice((.7, .9, 1.2, 1.2, 2)):.1f}" '
                   f'fill="#fff" opacity="{r.uniform(.25, .95):.2f}"/>' for _ in range(n))


def sapin(x, y, h, c):
    return "".join(f'<path d="M{x} {y - h * a:.0f} l{h * b:.0f} {h * .42:.0f} h{-2 * h * b:.0f}Z" fill="{c}" stroke="{c}" stroke-width="{h * .03:.1f}" stroke-linejoin="round"/>'
                   for a, b in ((1, .15), (.78, .21), (.55, .27))) + f'<rect x="{x - h * .03:.1f}" y="{y - h * .15:.0f}" width="{h * .06:.1f}" height="{h * .17:.0f}" fill="{c}"/>'


def foret(n, y, h, c, graine, vide=None):
    r = random.Random(graine)
    xs = [r.uniform(-20, 1940) for _ in range(n)]
    return "".join(sapin(round(x), y + r.uniform(-8, 14), h * r.uniform(.65, 1.2), c) for x in xs if not vide or not vide[0] < x < vide[1])


def nuage(x, y, e, o=.9, c="#ffffff"):
    return f'<g transform="translate({x} {y}) scale({e})" fill="{c}" opacity="{o}"><rect x="-120" y="-12" width="240" height="52" rx="26"/><circle cx="-45" cy="-10" r="45"/><circle cx="25" cy="-28" r="60"/><circle cx="78" cy="0" r="34"/></g>'


def pixels(liste):
    return "".join(f'<rect x="{x}" y="{y}" width="{c}" height="{c}" rx="{c / 5}" fill="{f}" opacity="{o}"/>' for x, y, c, f, o in liste)


BONNET = ('<g transform="translate(1922 74) rotate(4)"><path d="M-150 22 C-120 -110 -10 -170 95 -128 C150 -106 178 -60 188 -6 C150 -52 120 -50 118 26Z" fill="#d8343c"/>'
          '<path d="M95 -128 C150 -106 178 -60 188 -6 C160 -48 130 -58 108 -60Z" fill="#a92029"/><rect x="-168" y="4" width="306" height="50" rx="25" fill="#fff"/>'
          '<circle cx="190" cy="6" r="27" fill="#fff"/></g>')
LUNETTES = ('<g transform="translate(1410 208) rotate(6)"><path d="M-128 -34 H128" stroke="#15202b" stroke-width="13" stroke-linecap="round"/>'
            '<path d="M-126 -34 H-12 C-10 24 -34 48 -70 48 C-108 48 -128 20 -126 -34Z M126 -34 H12 C10 24 34 48 70 48 C108 48 128 20 126 -34Z" fill="#15202b"/>'
            '<path d="M-108 -22 L-70 -22 L-96 22Z M30 -22 L68 -22 L42 22Z" fill="#fff" opacity=".28"/></g>')
SCENES = {}


def scene(nom):
    return lambda f: SCENES.setdefault(nom, f)


@scene("Espace")
def _():
    return (degrade("c", (0, "#0b1030"), (.6, "#1b1d52"), (1, "#3a2a6b")) + degrade("n1", (0, "#1fc7b8aa"), (1, "#1fc7b800"), rad=(420, 760, 760))
            + degrade("n2", (0, "#b04fd088"), (1, "#b04fd000"), rad=(1500, 180, 720)) + degrade("p", (0, "#ffd9a0"), (.5, "#f08a5d"), (1, "#8c3b63"))
            + degrade("l", (0, "#dfe6f2"), (1, "#8d9ab4")),
            plein("url(#c)") + plein("url(#n1)") + plein("url(#n2)") + etoiles(420, 3)
            + '<g transform="rotate(-18 520 360)"><ellipse cx="520" cy="360" rx="310" ry="62" fill="none" stroke="#ffe0b8" stroke-width="16" opacity=".55"/>'
              '<circle cx="520" cy="360" r="165" fill="url(#p)"/><path d="M362 312 Q520 350 678 312 M356 372 Q520 412 684 372 M378 446 Q520 474 660 446" stroke="#fff" stroke-width="12" fill="none" opacity=".16"/>'
              '<path d="M210 360 A310 62 0 0 0 830 360" fill="none" stroke="#ffe9cc" stroke-width="16" opacity=".9"/></g>'
            + '<ellipse cx="1370" cy="1330" rx="900" ry="410" fill="url(#l)"/><g fill="#7685a3" opacity=".55"><ellipse cx="1010" cy="1010" rx="70" ry="16"/><ellipse cx="1700" cy="1002" rx="52" ry="12"/><ellipse cx="1230" cy="1050" rx="90" ry="17"/></g>'
            + '<path d="M1690 962 V730" stroke="#e8eef7" stroke-width="7"/><path d="M1692 734 q50 -24 95 0 t95 0 v92 q-48 24 -95 0 t-95 0Z" fill="#2fd3b8"/>' + pixels([(1722, 772, 34, "#fff", 1), (1764, 752, 14, "#fff", .9)])
            + pix("rire", 1420, 950, 470))


@scene("Montagne")
def _():
    return (degrade("c", (0, "#5b7fc0"), (.5, "#f3b8a6"), (.8, "#ffe2b8")) + degrade("s", (0, "#fff6d8"), (.15, "#ffe7b0cc"), (1, "#ffe7b000"), rad=(640, 560, 520))
            + degrade("b", (0, "#ffffff00"), (1, "#ffffff99")),
            plein("url(#c)") + plein("url(#s)") + '<circle cx="640" cy="560" r="62" fill="#fffbe8"/>' + nuage(300, 210, .9, .5) + nuage(1420, 160, 1.2, .55)
            + crete(600, 120, 4, "#a99ac2", rude=.52) + plein("url(#b)").replace('height="1080"', 'height="300" y="480"') + crete(720, 95, 9, "#6f7fb0", rude=.5)
            + crete(830, 70, 12, "#40648f", rude=.48) + foret(70, 890, 90, "#2c5273", 5) + crete(925, 26, 22, "#1f4a5c", rude=.3) + foret(26, 1000, 190, "#173a49", 8, (1080, 1840))
            + '<path d="M900 1100 Q1400 850 1960 960 V1100Z" fill="#23616a"/>' + pix("salut", 1450, 972, 460))


@scene("Plage")
def _():
    vagues = "".join(f'<path d="M-20 {y} q60 -14 120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0" fill="none" stroke="#fff" stroke-width="3" opacity=".22"/>' for y in (640, 676, 720, 772))
    palme = "".join(f'<path d="M0 0 Q{110 * math.cos(a):.0f} {-95 + 60 * math.sin(a):.0f} {235 * math.cos(a):.0f} {60 + 95 * math.sin(a):.0f} Q{95 * math.cos(a):.0f} {-38 + 60 * math.sin(a):.0f} 0 0Z" fill="{c}"/>'
                    for a, c in ((.1, "#17756b"), (3.0, "#17756b"), (-.6, "#1f8f7d"), (3.8, "#1f8f7d"), (-1.2, "#27a58d"), (4.4, "#27a58d")))
    return (degrade("c", (0, "#2f9bd8"), (1, "#c9f1f4")) + degrade("m", (0, "#1590b8"), (1, "#45d6cd")) + degrade("s", (0, "#ffe9bb"), (1, "#f2c884")),
            plein("url(#c)") + '<circle cx="1180" cy="190" r="78" fill="#fff3c4"/><circle cx="1180" cy="190" r="130" fill="#fff3c4" opacity=".3"/>' + nuage(760, 190, 1.1) + nuage(1600, 300, .8, .8)
            + '<rect y="560" width="1920" height="520" fill="url(#m)"/>' + vagues + '<path d="M700 600 l70 -120 l0 120Z M762 600 l0 -96 l-46 96Z" fill="#fff"/><path d="M676 606 h130 l-22 26 h-84Z" fill="#e8615c"/>'
            + '<path d="M-20 880 Q500 780 1000 850 T1940 780 V1100 H-20Z" fill="#fff" opacity=".7"/><path d="M-20 900 Q500 800 1000 872 T1940 802 V1100 H-20Z" fill="url(#s)"/>'
            + '<path d="M250 960 Q290 700 214 470" stroke="#8a5a3c" stroke-width="30" fill="none" stroke-linecap="round"/><g transform="translate(212 470)">' + palme + '</g>'
            + pix("rire", 1430, 985, 480, devant=LUNETTES))


@scene("Terril")
def _():
    lampes = "".join(f'<rect x="{x}" y="{y}" width="9" height="12" fill="#ffd27a" opacity=".9"/>' for x, y in ((98, 852), (140, 852), (262, 838), (330, 860), (372, 860), (468, 846), (560, 862), (604, 862)))
    maisons = "".join(f'<path d="M{x} 1000 V{y} l{l / 2} {-t} l{l / 2} {t} V1000Z" fill="#2a2338"/>' for x, y, l, t in ((70, 838, 120, 44), (190, 838, 60, 30), (236, 822, 70, 36), (306, 846, 110, 42), (440, 832, 70, 38), (530, 848, 120, 44)))
    belle = ('<g stroke="#241d33" fill="none" stroke-width="13" stroke-linecap="square"><path d="M720 900 L772 560 M850 900 L800 560 M760 640 H812 M748 720 H826 M738 800 H838 M746 720 L812 640 M738 800 L826 720 M726 880 L838 800"/>'
             '<path d="M800 575 L960 900" stroke-width="10"/></g><g fill="none" stroke="#241d33"><circle cx="786" cy="540" r="46" stroke-width="10"/><path d="M786 494 V586 M740 540 H832 M753 507 L819 573 M819 507 L753 573" stroke-width="5"/></g>')
    return (degrade("c", (0, "#33386f"), (.45, "#b0577f"), (.72, "#f59a6c"), (1, "#ffd79a")) + degrade("s", (0, "#fff0c4"), (.2, "#ffcf8acc"), (1, "#ffb07000"), rad=(1120, 720, 560))
            + degrade("t", (0, "#5a3a5e"), (1, "#2f2740")) + degrade("u", (0, "#7b4a6b"), (1, "#4a3253")),
            plein("url(#c)") + etoiles(60, 5, 300) + plein("url(#s)") + '<circle cx="1120" cy="730" r="66" fill="#fff3d0"/>'
            + '<path d="M1180 1000 L1560 520 Q1600 480 1650 524 L1960 860 V1000Z" fill="url(#u)"/><path d="M-20 1000 V800 L300 470 Q344 428 392 470 L900 1000Z" fill="url(#t)"/>'
              '<path d="M344 446 L470 700 L430 860 M392 470 L640 800" stroke="#f0a07a" stroke-width="5" opacity=".25" fill="none"/>'
            + belle + maisons + lampes + crete(945, 14, 7, "#2b3a44", rude=.3) + '<path d="M860 1100 Q1400 890 1960 980 V1100Z" fill="#35505a"/>' + pix("salut", 1440, 990, 470, "brightness(.95) saturate(.95)"))


@scene("Forêt")
def _():
    r = random.Random(4)
    lucioles = "".join(f'<circle cx="{r.uniform(60, 1860):.0f}" cy="{r.uniform(420, 980):.0f}" r="{r.uniform(2, 5):.1f}" fill="#f6ffb0" filter="url(#lueur)"/>' for _ in range(46))
    return (degrade("c", (0, "#0f3a46"), (.6, "#3c9a8c"), (1, "#bfe8c8")) + degrade("l", (0, "#f4ffdcbb"), (1, "#f4ffdc00"), rad=(960, 330, 760)) + degrade("b", (0, "#d6f5e200"), (1, "#d6f5e288")),
            plein("url(#c)") + plein("url(#l)") + foret(60, 700, 330, "#5fae9f", 1) + '<rect y="380" width="1920" height="360" fill="url(#b)"/>' + foret(44, 810, 430, "#2f7d76", 2)
            + '<rect y="500" width="1920" height="360" fill="url(#b)" opacity=".7"/>' + foret(24, 985, 580, "#15504f", 3, (1130, 1770)) + crete(955, 22, 14, "#0e3d3c", rude=.3)
            + "".join(f'<g transform="translate({x} {y}) scale({e})"><path d="M-10 0 Q-6 -30 -8 -44 H8 Q6 -30 10 0Z" fill="#f4ead6"/><path d="M-40 -40 Q0 -100 40 -40Z" fill="#e8615c"/><circle cx="-12" cy="-56" r="6" fill="#fff"/><circle cx="14" cy="-52" r="5" fill="#fff"/></g>' for x, y, e in ((1090, 1010, 1), (1146, 1030, .7), (1760, 1000, 1.2)))
            + lucioles + pix("calme", 1440, 995, 470))


@scene("Océan")
def _():
    r = random.Random(8)
    poisson = lambda x, y, e, c: f'<g transform="translate({x} {y}) scale({e} {abs(e)})"><path d="M-46 0 Q0 -40 50 0 Q0 40 -46 0Z M-40 0 L-78 -26 V26Z" fill="{c}"/><circle cx="26" cy="-6" r="5" fill="#0b2a42"/></g>'
    algue = lambda x, h, c: f'<path d="M{x} 1080 q-34 {-h * .25:.0f} 0 {-h * .5:.0f} t0 {-h * .5:.0f}" stroke="{c}" stroke-width="20" stroke-linecap="round" fill="none"/>'
    return (degrade("c", (0, "#3cc4d6"), (.5, "#157aa6"), (1, "#0b3560")) + degrade("r", (0, "#ffffff66"), (1, "#ffffff00")) + degrade("s", (0, "#d9c08d"), (1, "#8f8469")),
            plein("url(#c)") + "".join(f'<path d="M{x} -10 h{l} l{d} 900 h{-l * 2.4}Z" fill="url(#r)" opacity=".4"/>' for x, l, d in ((260, 90, -160), (620, 130, -60), (1080, 80, 60), (1480, 120, 200)))
            + crete(880, 50, 5, "#0f4d74", rude=.42) + '<path d="M-20 960 Q600 880 1200 940 T1960 920 V1100 H-20Z" fill="url(#s)"/>'
            + "".join(algue(x, h, c) for x, h, c in ((90, 330, "#1f9d82"), (150, 240, "#2fd3b8"), (215, 390, "#17806f"), (900, 180, "#1f9d82"), (1800, 340, "#17806f"), (1858, 230, "#2fd3b8")))
            + '<g fill="none" stroke="#f0787a" stroke-width="22" stroke-linecap="round"><path d="M470 990 V880 M470 930 L420 870 M470 910 L520 850 M420 870 V830 M520 850 V810"/></g>'
            + poisson(420, 420, 1.3, "#ffb45c") + poisson(560, 500, .9, "#ffd27a") + poisson(330, 540, .8, "#ffb45c") + poisson(1010, 300, -1, "#ff8f7a") + poisson(860, 620, .7, "#b9f3ea")
            + "".join(f'<circle cx="{1480 + r.uniform(-90, 120):.0f}" cy="{r.uniform(60, 480):.0f}" r="{r.uniform(6, 22):.0f}" fill="#fff" fill-opacity=".14" stroke="#fff" stroke-opacity=".6" stroke-width="2.5"/>' for _ in range(17))
            + pix("rire", 1430, 985, 460, "hue-rotate(4deg) brightness(.96)"))


@scene("Ville")
def _():
    r = random.Random(12)
    def immeubles(n, base, hmin, hmax, c, lum):
        s, x = "", -30
        while x < 1940:
            l, h = r.randint(70, 150), r.randint(hmin, hmax)
            s += f'<rect x="{x}" y="{base - h}" width="{l}" height="{h + 400}" rx="6" fill="{c}"/>'
            if lum:
                s += "".join(f'<rect x="{x + 13 + a * 22}" y="{base - h + 18 + b * 28}" width="11" height="15" rx="2" fill="{r.choice(("#ffd27a", "#ffe7b0", "#8ce5d5"))}" opacity="{r.uniform(.5, .95):.2f}"/>'
                             for a in range((l - 18) // 22) for b in range(h // 28) if r.random() < .33)
            x += l + r.randint(-4, 16)
        return s
    return (degrade("c", (0, "#141a3c"), (.6, "#3b3a7c"), (1, "#c4648f")) + degrade("l", (0, "#fff8e0"), (.18, "#fff1c855"), (1, "#fff1c800"), rad=(1130, 230, 420)),
            plein("url(#c)") + etoiles(150, 6, 560) + plein("url(#l)") + '<circle cx="1130" cy="230" r="66" fill="#fff6dc"/>' + immeubles(0, 840, 160, 380, "#3a3f7a", False) + immeubles(0, 900, 150, 420, "#20264f", True)
            + '<rect y="958" width="1920" height="130" fill="#131735"/><rect y="952" width="1920" height="10" fill="#2fd3b8" opacity=".8"/><rect y="940" width="1920" height="34" fill="#2fd3b8" opacity=".25" filter="url(#flou8)"/>'
            + pix("salut", 1440, 992, 480))


@scene("Néon")
def _():
    lignes = "".join(f'<path d="M960 640 L{960 + k * 190} 1090" />' for k in range(-14, 15)) + "".join(f'<path d="M0 {640 + 440 * (k / 11) ** 2.2:.0f} H1920"/>' for k in range(1, 12))
    bandes = "".join(f'<rect x="600" y="{y}" width="720" height="{h}" fill="#7a2079" clip-path="url(#rond)"/>' for y, h in ((430, 7), (474, 11), (520, 15), (568, 20), (616, 24)))
    return (degrade("c", (0, "#120a33"), (.6, "#46156b"), (1, "#c22c86")) + degrade("s", (0, "#ffe16b"), (.55, "#ff7a6b"), (1, "#ff3d9a")) + degrade("g", (0, "#1b0b3f"), (1, "#0d0826")) + '<clipPath id="rond"><circle cx="960" cy="400" r="240"/></clipPath>',
            '<rect width="1920" height="641" fill="url(#c)"/>' + etoiles(200, 2, 520) + '<circle cx="960" cy="400" r="270" fill="#ff5fa0" opacity=".45" filter="url(#flou60)"/><circle cx="960" cy="400" r="240" fill="url(#s)"/>' + bandes
            + '<path d="M-20 641 L160 470 L300 560 L470 420 L640 641Z M1290 641 L1460 480 L1600 570 L1760 430 L1960 641Z" fill="#1c0b44" stroke="#2fd3e8" stroke-width="3"/>'
            + '<rect y="640" width="1920" height="440" fill="url(#g)"/><g stroke="#ff4fb0" stroke-width="2.6" fill="none" opacity=".85">' + lignes + '</g><rect y="636" width="1920" height="7" fill="#ff8fd0" filter="url(#lueur)"/>'
            + pix("rire", 1440, 985, 490, "saturate(1.15)", devant=LUNETTES))


@scene("Noël")
def _():
    r = random.Random(3)
    flocons = "".join(f'<circle cx="{r.uniform(0, 1920):.0f}" cy="{r.uniform(0, 1080):.0f}" r="{r.uniform(1.5, 6):.1f}" fill="#fff" opacity="{r.uniform(.4, .95):.2f}"/>' for _ in range(230))
    boules = "".join(f'<circle cx="{x}" cy="{y}" r="13" fill="{c}"/><circle cx="{x - 4}" cy="{y - 4}" r="4" fill="#fff" opacity=".7"/>' for x, y, c in ((380, 520, "#ffd27a"), (440, 580, "#e8615c"), (350, 640, "#8ce5d5"), (460, 700, "#ffd27a"), (390, 760, "#e8615c"), (300, 780, "#ffd27a"), (520, 800, "#8ce5d5"), (420, 850, "#ffd27a")))
    cadeau = lambda x, y, l, h, c, d: f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="6" fill="{c}"/><path d="M{x + l / 2} {y} v{h} M{x} {y + h * .4} h{l}" stroke="{d}" stroke-width="12"/><path d="M{x + l / 2} {y} q-34 -44 -44 -12 t44 12 q34 -44 44 -12 t-44 12" fill="none" stroke="{d}" stroke-width="9"/>'
    return (degrade("c", (0, "#14284f"), (.65, "#3f6d9c"), (1, "#a9d3e6")) + degrade("n", (0, "#ffffff"), (1, "#c9dcec")),
            plein("url(#c)") + etoiles(120, 9, 500) + crete(720, 80, 3, "#5f8fb6", rude=.45) + foret(60, 800, 170, "#2d5f80", 6) + crete(850, 30, 17, "#dcebf5", rude=.3)
            + sapin(410, 960, 560, "#17604f") + boules + '<path d="M410 366 l12 28 30 3 -23 20 7 30 -26 -16 -26 16 7 -30 -23 -20 30 -3Z" fill="#ffe07a" filter="url(#lueur)"/>'
            + '<path d="M-20 950 Q500 880 1000 930 T1960 900 V1100 H-20Z" fill="url(#n)"/>' + cadeau(560, 900, 110, 84, "#e8615c", "#ffe7b0") + cadeau(690, 926, 84, 64, "#2fae9b", "#fff")
            + pix("calme", 1440, 995, 470, ombre=.22, devant=BONNET) + flocons)


@scene("Circuit")
def _():
    r = random.Random(21)
    pistes = ""
    for _i in range(95):
        x, y, d = r.randrange(0, 1920, 40), r.randrange(0, 1080, 40), r.choice((-1, 1))
        a, b, c = r.randrange(80, 320, 40), r.randrange(40, 160, 40), r.randrange(40, 240, 40)
        k = r.choice(("#2fd3b8", "#2fd3b8", "#5f8fd0", "#ffc96b"))
        pistes += f'<g opacity="{r.uniform(.22, .7):.2f}"><path d="M{x} {y} h{d * a} l{d * b} {b} v{c}" fill="none" stroke="{k}" stroke-width="4" stroke-linejoin="round"/><circle cx="{x}" cy="{y}" r="8" fill="#0f2a35" stroke="{k}" stroke-width="4"/><circle cx="{x + d * (a + b)}" cy="{y + b + c}" r="8" fill="#0f2a35" stroke="{k}" stroke-width="4"/></g>'
    pattes = "".join(f'<path d="M{1180 + k * 46} 270 v-34 M{1180 + k * 46} 1000 v40 M1120 {330 + k * 50} h-36 M1740 {330 + k * 50} h36" stroke="#c9d3dc" stroke-width="12" stroke-linecap="round"/>' for k in range(12))
    return (degrade("c", (0, "#0f3040"), (1, "#0a1c28")) + degrade("l", (0, "#2fd3b866"), (1, "#2fd3b800"), rad=(1430, 640, 700)) + degrade("p", (0, "#2b3a48"), (1, "#18232e")),
            plein("url(#c)") + pistes + plein("url(#l)") + pattes + '<rect x="1110" y="260" width="640" height="750" rx="36" fill="url(#p)" stroke="#4a5b6b" stroke-width="4"/><circle cx="1164" cy="314" r="16" fill="#0f1a22"/>'
            + pix("poing", 1430, 962, 520))


@scene("Musique")
def _():
    r = random.Random(5)
    barres = "".join(f'<rect x="{k * 40 + 6}" y="{940 - h:.0f}" width="28" height="{h:.0f}" rx="8" fill="url(#e)" opacity="{.45 + .5 * h / 520:.2f}"/>' for k in range(48)
                     for h in [60 + 420 * abs(math.sin(k * .37) * math.cos(k * .11 + .6)) * r.uniform(.55, 1)])
    note = lambda x, y, e, a: f'<g transform="translate({x} {y}) rotate({a}) scale({e})" fill="#fff" opacity=".85"><ellipse cx="0" cy="0" rx="20" ry="15" transform="rotate(-20)"/><ellipse cx="78" cy="-14" rx="20" ry="15" transform="rotate(-20 78 -14)"/><path d="M12 -4 V-96 L96 -114 V-18 H88 V-84 L20 -70 V-4Z"/></g>'
    platine = lambda x: f'<circle cx="{x}" cy="1004" r="0"/><ellipse cx="{x}" cy="975" rx="120" ry="26" fill="#0c0f1e"/><ellipse cx="{x}" cy="972" rx="78" ry="16" fill="none" stroke="#3a4060" stroke-width="3"/><ellipse cx="{x}" cy="971" rx="32" ry="7" fill="#2fd3b8"/>'
    boutons = "".join(f'<rect x="{1370 + k * 36}" y="{962}" width="20" height="26" rx="4" fill="{c}"/>' for k, c in enumerate(("#2fd3b8", "#ffc96b", "#ff6f91", "#8ca6ff")))
    return (degrade("c", (0, "#1a1240"), (.6, "#4b2a86"), (1, "#1f1747")) + degrade("e", (0, "#ff6fb0"), (.5, "#8a6bff"), (1, "#2fd3e8")) + degrade("l", (0, "#8a6bffaa"), (1, "#8a6bff00"), rad=(1440, 520, 620)),
            plein("url(#c)") + "".join(f'<path d="M{x} -10 L{x + d} 1080 H{x + d + 260} L{x + 16} -10Z" fill="{c}" opacity=".13"/>' for x, d, c in ((300, -300, "#2fd3e8"), (700, 140, "#ff6fb0"), (1200, -420, "#ffc96b"), (1620, 60, "#2fd3b8")))
            + barres + plein("url(#l)") + note(1060, 400, 1.1, -12) + note(1760, 330, .9, 14) + note(900, 220, .7, 8) + pix("rire", 1440, 1040, 520, ombre=0)
            + '<path d="M1060 946 H1820 L1880 1100 H1000Z" fill="#232845"/><path d="M1060 946 H1820" stroke="#5a628e" stroke-width="5"/>' + platine(1220) + platine(1670) + boutons)


@scene("Atelier")
def _():
    outil = lambda x, t: f'<g transform="translate({x} 250)">{t}</g>'
    return (degrade("c", (0, "#3b5568"), (1, "#28394a")) + degrade("l", (0, "#ffe7b0aa"), (1, "#ffe7b000"), rad=(960, 150, 820)) + degrade("t", (0, "#c98d56"), (1, "#8f5c36")) + degrade("e", (0, "#1b2d50"), (1, "#0f1a30")),
            plein("url(#c)") + '<rect x="120" y="150" width="880" height="400" rx="18" fill="#8a6a4c"/><rect x="138" y="168" width="844" height="364" rx="10" fill="#a5805c"/>'
            + "".join(f'<circle cx="{170 + a * 42}" cy="{200 + b * 42}" r="4" fill="#7a5c41"/>' for a in range(20) for b in range(8))
            + outil(230, '<rect x="-14" y="0" width="28" height="100" rx="12" fill="#e8615c"/><rect x="-5" y="100" width="10" height="110" fill="#d3dce4"/>') + outil(330, '<rect x="-14" y="0" width="28" height="100" rx="12" fill="#ffc96b"/><rect x="-5" y="100" width="10" height="110" fill="#d3dce4"/>')
            + outil(450, '<path d="M-14 60 V200 a14 14 0 0 0 28 0 V60 a36 36 0 0 0 14 -56 l-14 26 h-28 l-14 -26 a36 36 0 0 0 14 56Z" fill="#c5d0da"/>')
            + outil(590, '<path d="M-8 90 L-40 215 M8 90 L40 215" stroke="#2fae9b" stroke-width="20" stroke-linecap="round"/><path d="M-22 86 L-6 0 H6 L22 86Z" fill="#c5d0da"/>')
            + '<g transform="translate(790 330)"><rect x="-100" y="-90" width="200" height="180" rx="14" fill="#2a3540"/><g stroke="#2fd3b8" stroke-width="7" fill="none"><rect x="-62" y="-52" width="124" height="104" rx="8"/><path d="M-30 -52 v-22 M0 -52 v-22 M30 -52 v-22 M-30 52 v22 M0 52 v22 M30 52 v22"/></g></g>'
            + '<path d="M960 -10 V70" stroke="#1d2832" stroke-width="8"/><path d="M880 130 Q890 62 960 62 T1040 130Z" fill="#2fae9b"/><ellipse cx="960" cy="132" rx="52" ry="14" fill="#fff3c4"/>' + plein("url(#l)")
            + '<rect y="900" width="1920" height="190" fill="url(#t)"/><rect y="894" width="1920" height="14" fill="#dba56e"/>'
            + '<g><rect x="300" y="560" width="440" height="290" rx="18" fill="#1d2832"/><rect x="318" y="578" width="404" height="254" rx="8" fill="url(#e)"/>' + pixels([(470, 660, 80, "#e9edf1", 1), (560, 632, 26, "#2fd3b8", 1)])
            + '<path d="M250 900 L300 850 H740 L790 900Z" fill="#c5d0da"/><rect x="250" y="896" width="540" height="14" rx="7" fill="#93a1ae"/></g>'
            + '<g transform="translate(930 900)"><rect x="-40" y="-86" width="80" height="86" rx="10" fill="#e9edf1"/><path d="M40 -68 q40 4 0 46" stroke="#e9edf1" stroke-width="13" fill="none"/><rect x="-14" y="-58" width="26" height="26" rx="5" fill="#2fd3b8"/></g>' + pix("salut", 1450, 975, 520))


@scene("Lumière bleue")
def _():
    faisceaux = "".join(f'<path d="M640 470 L1960 {a} V{b}Z" fill="#bfe6ff" opacity="{o}"/>' for a, b, o in ((-260, 120, .16), (180, 420, .13), (520, 820, .12), (900, 1300, .10)))
    return (degrade("c", (0, "#06203f"), (1, "#041427")) + degrade("l", (0, "#e6f7ff"), (.12, "#6cc4ffdd"), (.5, "#1d6fc466"), (1, "#0b3a7000"), rad=(640, 480, 1150)),
            plein("url(#c)") + plein("url(#l)") + f'<g filter="url(#flou8)">{faisceaux}</g>'
            + '<rect x="430" y="360" width="250" height="250" rx="50" fill="#fff" opacity=".9" filter="url(#lueur)"/><rect x="712" y="262" width="92" height="92" rx="19" fill="#7ff0dd" filter="url(#lueur)"/>'
            + pixels([(300, 660, 70, "#bfe6ff", .35), (250, 300, 46, "#bfe6ff", .3), (850, 460, 40, "#bfe6ff", .45), (760, 690, 58, "#bfe6ff", .3)])
            + '<ellipse cx="1440" cy="975" rx="420" ry="46" fill="#2b8fe0" opacity=".35" filter="url(#flou60)"/>' + pix("salut", 1440, 980, 500, "brightness(.97)"))


@scene("Collines claires")
def _():
    vague = lambda y, a, c, d: f'<path d="M-20 {y} C400 {y - a} 700 {y + a} 1100 {y - a * .3} S1700 {y - a * 1.4} 1960 {y - a * .2} V1100 H-20Z" fill="url(#{c})" opacity="{d}"/>'
    return (degrade("c", (0, "#d6ecff"), (.6, "#ffe9e4"), (1, "#fff6e0")) + degrade("a", (0, "#ffb3a7"), (1, "#ff8fa8")) + degrade("b", (0, "#a78bfa"), (1, "#6f7bf0")) + degrade("d", (0, "#4fb8f0"), (1, "#2a86d8")) + degrade("e", (0, "#4fe0c8"), (1, "#1fae9b")),
            plein("url(#c)") + '<circle cx="420" cy="260" r="80" fill="#fff" opacity=".9"/><circle cx="420" cy="260" r="130" fill="#fff" opacity=".35"/>' + nuage(900, 240, .9, .8) + nuage(1500, 180, 1.2, .85)
            + vague(620, 150, "a", .85) + vague(740, 130, "b", .88) + vague(860, 110, "d", .92) + vague(970, 80, "e", 1) + pix("rire", 1440, 985, 480))


# ---- Fonds sobres, sans Pix. Chacun existe en clair et en sombre (« Nom » et « Nom nuit ») :
# « pixel-os theme » passe de l'un à l'autre. Dessinés en 1600 x 900.
# Paysages : ciel haut, ciel bas, astre, quatre plans du plus loin au plus près
PALETTES = {
    "Collines": ("#BFE0F5 #FFF3DF #FFD27A #BFDFCC #8FC8AE #5BA98D #2F8470", "#0B1426 #2A4A68 #E8EFF8 #1F3D4E #193241 #122734 #0B1B26"),
    "Terrils": ("#AFCDEB #FFDCC0 #FFF1D0 #CDBBCB #A296B8 #70739D #434F70", "#17132F #7A4260 #FFC08A #54365E #3C2B50 #281F40 #17132A"),
    "Vagues": ("#EAF6FB #BDE2EE #FFFFFF #98D3E2 #62B7D1 #3493B7 #1D6E95", "#06111C #103249 #D8ECF7 #14475F #10394F #0B2B3E #071D2C")}
PLANS = {
    "Collines": ("M0 610Q260 480 560 590T1120 560T1600 600V900H0Z", "M0 680Q330 560 700 670T1300 640T1600 670V900H0Z", "M0 760Q220 660 620 750T1260 720T1600 770V900H0Z", "M0 840Q400 750 860 830T1600 810V900H0Z"),
    "Terrils": ("M0 640Q160 620 330 440Q350 420 372 440Q540 630 760 640Q930 600 1080 470Q1102 450 1124 470Q1290 630 1600 650V900H0Z",
                "M0 720Q300 700 560 520Q584 500 610 520Q820 700 1050 715Q1250 690 1400 570Q1424 550 1448 570Q1540 660 1600 690V900H0Z",
                "M0 700Q60 670 140 610Q164 592 188 610Q380 770 700 780Q980 760 1160 650Q1184 634 1208 650Q1380 770 1600 790V900H0Z", "M0 850Q420 790 820 840T1600 830V900H0Z"),
    "Vagues": ("M0 560C200 500 330 500 530 560S860 620 1070 560S1400 500 1600 560V900H0Z", "M0 650C180 710 360 710 540 650S900 590 1080 650S1420 710 1600 650V900H0Z",
               "M0 740C220 680 340 680 560 740S900 800 1100 740S1400 680 1600 740V900H0Z", "M0 825C200 875 380 875 560 825S900 780 1100 825S1420 875 1600 825V900H0Z")}
SARCELLE, VIF = "#128371", "#2FD3B8"


def halo(nom, couleur, force):
    return f'<radialGradient id="{nom}"><stop stop-color="{couleur}" stop-opacity="{force}"/><stop offset="1" stop-color="{couleur}" stop-opacity="0"/></radialGradient>'


def rond(x, y, r, f):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}"/>'


def biais(haut, bas):
    return f'<linearGradient id="c" x2="1" y2="1"><stop stop-color="{haut}"/><stop offset="1" stop-color="{bas}"/></linearGradient>'


def paysage(nom, nuit):
    p = PALETTES[nom][nuit].split()
    ciel = "" if not nuit or nom == "Terrils" else "".join(
        f'<circle cx="{i * 347 % 1600}" cy="{i * i * 37 % 430}" r="{1 + i % 3 * .7}" fill="#fff" opacity="{.3 + i % 4 * .16:.2f}"/>' for i in range(46))
    return (degrade("c", (0, p[0]), (1, p[1])) + halo("h", p[2], .7),
            plein("url(#c)") + ciel + rond(1130, 330, 250, "url(#h)") + rond(1130, 330, 62, p[2])
            + "".join(f'<path d="{d}" fill="{c}"/>' for d, c in zip(PLANS[nom], p[3:])))


def aurore(nuit):
    haut, bas, *voiles = ("#0A1022", "#152544", VIF, "#7C6BFF", "#2FD3B8") if nuit else ("#F3F1FC", "#DDEBF7", VIF, "#B9ACFF", "#9FE6D8")
    formes = ("M0 260C300 90 560 420 900 230S1400 60 1600 220V640C1380 480 1180 700 880 610S320 560 0 720Z", "M0 440C260 330 520 600 820 430S1330 300 1600 470V850C1300 690 1100 880 800 800S260 760 0 880Z",
              "M0 90C340 210 620 40 960 160S1420 240 1600 80V470C1350 560 1100 350 820 440S300 520 0 380Z")
    return (degrade("c", (0, haut), (1, bas)) + "".join(degrade(f"v{i}", (0, v + "00"), (.55, v + "9e"), (1, v + "00")) for i, v in enumerate(voiles)),
            plein("url(#c)") + "".join(f'<path d="{d}" fill="url(#v{i})"/>' for i, d in enumerate(formes)))


def uni(nuit):
    a, v = (SARCELLE, VIF) if nuit else (VIF, SARCELLE)
    return (biais(*(("#1A2634", "#0F1822") if nuit else ("#EDF3F8", "#D3E2EE"))) + halo("a", a, .75 if nuit else .6) + halo("b", v, .4 if nuit else .35),
            plein("url(#c)") + rond(1350, 800, 1000, "url(#a)") + rond(100, 60, 700, "url(#b)"))


def carres(nuit):
    q, o, vif = ("#8FA9C9", .22, VIF) if nuit else ("#fff", .6, SARCELLE)
    return (biais(*(("#1A2634", "#0F1822") if nuit else ("#EDF3F8", "#D3E2EE"))) + halo("a", SARCELLE if nuit else VIF, .6 if nuit else .5) + halo("b", "#3B3F8C" if nuit else "#BDC2F5", .75),
            plein("url(#c)") + rond(1330, 700, 820, "url(#a)") + rond(60, 880, 760, "url(#b)")
            + "".join(f'<rect x="{x}" y="{y}" width="{t}" height="{t}" rx="{t * .22:.1f}" fill="{c}" opacity="{f}"/>' for x, y, t, f, c in (
                (190, 240, 170, o, q), (60, 430, 210, o, q), (300, 430, 104, o, q), (436, 550, 52, o, q), (60, 668, 76, o, q), (388, 330, 80, 1, vif), (490, 262, 40, .6, vif))))


for nom, dessine in {"Pixels": carres, "Aurore": aurore, "Uni": uni, **{n: (lambda nuit, n=n: paysage(n, nuit)) for n in PALETTES}}.items():
    for nuit in (False, True):
        def sobre(dessine=dessine, nuit=nuit):
            defs, dessin = dessine(nuit)
            return defs, f'<g transform="scale(1.2)">{dessin}</g>'
        SCENES[nom + " nuit" * nuit] = sobre


# --- Pix en action : le pantin articulé, habillé et au travail (voir pantin.py)

def tr(d, c, l=8, o=1): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{l}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def fo(d, c, o=1): return f'<path d="{d}" fill="{c}" opacity="{o}"/>'
def bo(x, y, w, h, c, r=0, o=1): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" opacity="{o}"/>'
def ov(x, y, a, b, c, o=1): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" opacity="{o}"/>'
def ici(x, y, s, e=1, r=0): return f'<g transform="translate({x} {y}) rotate({r}) scale({e})">{s}</g>'


def echarpe(c, c2): return (fo("M-72 316 Q0 356 72 316 L82 338 Q0 384 -82 338Z", c) + tr("M-40 339 L-46 358 M0 346 V366 M40 339 L46 358", c2, 9) + fo("M30 350 L66 342 L86 432 L50 440Z", c) + fo("M58 384 l19 -4 4 17 -19 4Z M65 414 l19 -4 2 14 -19 4Z", c2))


CASQUE = (fo("M-142 118 C-142 -8 142 -8 142 118 Q0 78 -142 118Z", "#FFC629") + fo("M-26 16 Q0 -2 26 16 L30 88 Q0 82 -30 88Z", "#FFD968")
          + fo("M-164 124 Q0 66 164 124 Q168 138 154 140 Q0 92 -154 140 Q-168 138 -164 124Z", "#F0AE0C"))
PAILLE = (ov(0, 92, 218, 34, "#D9A648") + fo("M-122 88 C-118 -34 118 -34 122 88 Q0 112 -122 88Z", "#EFC46B") + fo("M-124 62 Q0 90 124 62 L123 88 Q0 114 -123 88Z", "#D8443F") + tr("M-206 92 Q0 142 206 92", "#C08F34", 5, .6))
TOQUE = (fo("M-104 78 L-112 6 C-186 -18 -160 -112 -88 -98 C-66 -158 66 -158 88 -98 C160 -112 186 -18 112 6 L104 78 Q0 44 -104 78Z", "#FDFEFF") + tr("M-52 22 V-24 M0 14 V-34 M52 22 V-24", "#D5DEE8", 6) + fo("M-106 80 L-109 40 Q0 6 109 40 L106 80 Q0 46 -106 80Z", "#E8EEF5"))
BERET = fo("M-126 92 C-190 60 -150 -46 10 -42 C150 -38 178 40 126 84 Q0 46 -126 92Z", "#C4373F") + fo("M-126 92 Q0 46 126 84 L122 102 Q0 64 -122 108Z", "#93242C") + tr("M12 -40 q2 -18 14 -24", "#93242C", 10)
TUQUE = fo("M-140 102 C-140 -30 140 -30 140 102 Q0 58 -140 102Z", "#E2574C") + fo("M-146 78 Q0 30 146 78 L148 118 Q0 70 -148 118Z", "#FFF") + ov(0, -14, 32, 32, "#FFF") + tr("M-92 40 l22 -18 22 14 22 -18 26 12 26 -12 22 18 22 -14 22 18", "#FFD9D4", 7)
CASQUETTE = fo("M-140 104 C-140 -14 140 -14 140 104 Q0 62 -140 104Z", "#3B4CCA") + fo("M-60 18 Q0 -6 60 18 Q70 50 66 76 Q0 62 -66 76 Q-70 50 -60 18Z", "#FFF", .92) + fo("M20 84 Q118 74 206 120 Q196 138 170 132 Q90 104 20 104Z", "#2B3796") + bo(-16, 26, 32, 32, "#2FD3B8", 7)


@scene("Cuisine")
def _():
    r = random.Random(4)
    carreaux = "".join(bo(x * 96 + 3, y * 96 + 3, 90, 90, r.choice(("#FFF6E8", "#FDEFD9", "#FFF1DE")), 8) for x in range(20) for y in range(8))
    etagere = bo(150, 300, 720, 22, "#A8683A", 6) + "".join(bo(190 + i * 100, 210, 66, 90, c, 12) + bo(196 + i * 100, 194, 54, 22, "#8A5530", 6) + bo(196 + i * 100, 246, 54, 28, "#fff", 4, .8) for i, c in enumerate(("#E2574C", "#F5B84B", "#5BB98B", "#7B8CDE", "#E58FB1")))
    usten = tr("M720 330 V430 M790 330 V410 M850 330 V430", "#7A8794", 9) + ov(720, 460, 26, 36, "#94A1AE") + bo(768, 405, 44, 70, "#94A1AE", 8) + tr("M836 430 q14 50 28 0 M829 430 q21 66 42 0", "#94A1AE", 5)
    plan = bo(0, 800, 1920, 40, "#C98B55") + bo(0, 840, 1920, 240, "#5FA79A") + "".join(bo(40 + i * 330, 870, 290, 190, "#74BDAF", 12) + bo(160 + i * 330, 890, 50, 12, "#FFF6E8", 6) for i in range(6))
    saladier = fo("M260 690 H520 Q510 800 390 800 Q270 800 260 690Z", "#F5B84B") + ov(390, 690, 130, 20, "#FFE9B8") + tr("M430 690 L520 560", "#8A5530", 14)
    lait = bo(590, 660, 84, 140, "#fff", 10) + fo("M590 662 L632 616 L674 662Z", "#DCE8F5") + bo(590, 710, 84, 40, "#7FB4E6") + "".join(ov(x, 782, 22, 26, "#F3D3B0") for x in (730, 772))
    poele = tr("M0 0 H70", "#2B333D", 20) + fo("M66 -22 H262 Q256 26 226 26 H102 Q72 26 66 -22Z", "#39434F") + bo(60, -30, 208, 12, "#4D5A68", 6)
    crepe = ici(1690, 330, ov(0, 0, 92, 24, "#E9A95B") + ov(0, -6, 86, 19, "#F8CE8B") + ov(-24, -8, 22, 6, "#E9A95B", .6) + ov(30, -4, 16, 5, "#E9A95B", .6), 1, -16) + tr("M1610 440 q-16 -26 0 -50 M1690 440 q-16 -26 0 -50 M1770 440 q-16 -26 0 -50", "#fff", 8, .85)
    tablier = bo(-110, 418, 220, 90, "#FDFEFF") + fo("M-62 330 L-40 330 L-34 420 H-62Z M62 330 L40 330 L34 420 H62Z", "#FDFEFF")
    return (degrade("l", (0, "#FFE9BE"), (1, "#FFE9BE00"), rad=(1300, 200, 900)),
            plein("#EBD9BD") + carreaux + plein("url(#l)") + etagere + usten + plan + saladier + lait + crepe
            + pantin(1330, 1062, 690, g=dict(main="ouverte", angle=12), d=dict(angle=66, objet=poele), rire=True, tete=3, habits=tablier, chapeau=TOQUE,
                     devant=fo("M-86 466 Q0 510 86 466 L96 560 Q0 590 -96 560Z", "#FDFEFF") + bo(-34, 512, 68, 44, "#E3EBF3", 10) + tr("M-86 466 Q0 510 86 466", "#D5DEE8", 5)))


@scene("Skate")
def _():
    planche = fo("M-214 634 Q-190 660 -150 660 H150 Q190 660 214 634 L222 642 Q196 680 150 680 H-150 Q-196 680 -222 642Z", "#FF8A3D") + ov(-112, 700, 22, 22, "#FFF3D6") + ov(112, 700, 22, 22, "#FFF3D6") + ov(-112, 700, 8, 8, "#2B333D") + ov(112, 700, 8, 8, "#2B333D")
    ville = "".join(bo(x, 760 - h, w, h, c, 6) for x, w, h, c in ((40, 120, 250, "#C76B8F"), (190, 90, 330, "#B95D86"), (310, 140, 200, "#C76B8F"), (1010, 110, 230, "#C76B8F"), (1660, 120, 340, "#B95D86"), (1800, 120, 240, "#C76B8F")))
    return (degrade("c", (0, "#4B3F9E"), (.45, "#E0709A"), (.8, "#FFC27A"), (1, "#FFDFA0")) + degrade("r", (0, "#6E63C9"), (1, "#3C3486")),
            plein("url(#c)") + ov(720, 560, 150, 150, "#FFF1C4", .95) + ov(720, 560, 230, 230, "#FFF1C4", .22) + nuage(330, 220, 1.1, .5, "#FFD9E2") + nuage(1650, 170, .9, .45, "#FFD9E2") + ville
            + bo(0, 750, 1920, 330, "#5A4FB3") + fo("M0 560 C260 580 420 880 760 930 H1920 V1080 H0Z", "url(#r)") + tr("M0 560 C260 580 420 880 760 930 H1920", "#B8AFFF", 10)
            + "".join(tr(f"M{x} {y} l{a} {b}", "#fff", 7, .55) for x, y, a, b in ((930, 720, -110, 60), (960, 800, -140, 70), (1010, 870, -100, 48)))
            + ov(1390, 1000, 210, 18, "#1d1850", .5)
            + pantin(1370, 830, 600, g=dict(main="ouverte", angle=-30), d=dict(main="ouverte", angle=30), rire=True, tete=-5, jambes=(16, 16), tour=-16, ombre=0, chapeau=CASQUETTE,
                     dos=planche, habits=bo(-120, 300, 240, 220, "#FFF") + "".join(bo(-120, y, 240, 20, "#E2574C") for y in (344, 386, 430, 470))))


@scene("Jardin")
def _():
    r = random.Random(12)
    def fleur(x, y, e, c): return ici(x, y, tr("M0 0 V-90", "#3E8E4E", 7) + fo("M0 -30 q26 -26 42 -8 q-14 20 -42 8Z", "#4FA85F") + "".join(f'<ellipse cx="0" cy="-116" rx="14" ry="22" fill="{c}" transform="rotate({a} 0 -96)"/>' for a in range(0, 360, 60)) + ov(0, -96, 13, 13, "#FFD34D"), e)
    rang = "".join(fleur(60 + i * 118 + r.uniform(-18, 18), 960 + r.uniform(-10, 26), r.uniform(.85, 1.25), r.choice(("#FF7B8A", "#FFB2D0", "#B79CFF", "#FFFFFF", "#FF9F55"))) for i in range(9))
    serre = ici(330, 800, fo("M-210 0 V-190 L0 -320 L210 -190 V0Z", "#DFF6F4", .8) + tr("M-210 0 V-190 L0 -320 L210 -190 V0 M-210 -190 H210 M0 -320 V0 M-105 -255 V0 M105 -255 V0", "#fff", 9))
    arrosoir = tr("M-6 0 Q-6 -52 44 -44", "#2F8F83", 12) + fo("M-4 -22 H92 L102 88 H-14Z", "#3FB5A5") + tr("M96 60 L176 -14", "#3FB5A5", 18) + fo("M160 -40 L204 2 L190 14 L148 -26Z", "#2F8F83") + bo(-4, 8, 98, 12, "#fff", 0, .35)
    eau = "".join(tr(f"M{1712 + i * 22} {745 + i * 8} q{20 + i * 5} 70 {22 + i * 6} {130 + i * 8}", "#8ED7F5", 5, .85) for i in range(4))
    bouquet = "".join(ici(x, 30, f, .85, a) for x, a, f in ((-8, -24, fleur(0, 0, 1.2, "#FF7B8A")), (0, 0, fleur(0, 0, 1.4, "#FFFFFF")), (8, 24, fleur(0, 0, 1.2, "#B79CFF"))))
    return (degrade("c", (0, "#7CCBF2"), (.7, "#E4F7FB")) + degrade("h", (0, "#8ED081"), (1, "#4FA85F")),
            plein("url(#c)") + ov(1560, 180, 84, 84, "#FFF0A8") + ov(1560, 180, 140, 140, "#FFF0A8", .35) + nuage(420, 190, 1.2) + nuage(1060, 270, .8) + crete(700, 50, 4, "#A9DDA0", rude=.3) + crete(790, 34, 9, "url(#h)", rude=.3) + serre
            + "".join(ov(960, 960 + i * 56, 1100, 24, "#8A5B3A", .55) for i in range(3)) + rang + "".join(fleur(x, y, 1.05, c) for x, y, c in ((1760, 985, "#FFB2D0"), (1840, 1005, "#FF9F55"))) + eau
            + ici(1010, 420, fo("M0 0 C-50 -46 -70 10 0 14 C70 10 50 -46 0 0Z", "#FF9F55") + tr("M0 -6 V20", "#4A3428", 6), .9, 18)
            + pantin(1340, 1030, 660, g=dict(angle=98, objet=bouquet), d=dict(angle=62, objet=arrosoir), tete=4, chapeau=PAILLE,
                     habits=bo(-120, 424, 240, 100, "#3E6FB5") + fo("M-70 320 L-46 320 L-44 430 H-68Z M70 320 L46 320 L44 430 H68Z", "#3E6FB5") + ov(-56, 436, 8, 8, "#FFD34D") + ov(56, 436, 8, 8, "#FFD34D")))


@scene("Chantier")
def _():
    grue = tr("M560 900 V170 M620 900 V170 M560 170 H620 M300 190 H1060 M300 230 H1060 M590 90 L320 190 M590 90 L1040 190 M590 90 V170", "#F2A81D", 11) + tr(" ".join(f"M560 {y} L620 {y + 60} M620 {y} L560 {y + 60}" for y in range(230, 850, 60)) + " " + " ".join(f"M{x} 230 L{x + 40} 190 L{x + 80} 230" for x in range(300, 1000, 80)), "#F2A81D", 6) + bo(310, 230, 90, 70, "#6B7785", 6) + tr("M960 230 V400 l-60 50 M960 400 l60 50", "#39434F", 6) + bo(880, 450, 160, 26, "#D8443F", 4)
    immeuble = bo(90, 520, 360, 400, "#C9D6E2") + "".join(bo(90, y, 360, 16, "#93A5B6") for y in (520, 650, 780)) + "".join(bo(x, 520, 18, 400, "#93A5B6") for x in (90, 260, 432)) + "".join(bo(x, y, 90, 74, "#8FD0EA", 4) for x in (140, 316) for y in (560, 690, 820))
    cle = ici(0, 0, bo(-13, -130, 26, 210, "#AEBBC8", 12) + fo("M-40 -190 Q-52 -120 0 -116 Q52 -120 40 -190 L18 -196 V-156 H-18 V-196Z", "#C7D2DC") + ov(0, 74, 20, 20, "#C7D2DC") + ov(0, 74, 9, 9, "#6B7785"), 1, 12)
    gilet = fo("M-120 300 H-34 Q-46 400 -30 520 H-120Z M120 300 H34 Q46 400 30 520 H120Z", "#FF7A1F") + bo(-120, 440, 240, 20, "#FFF3B0") + fo("M-84 300 h18 l-4 220 h-18Z M84 300 h-18 l4 220 h18Z", "#FFF3B0")
    cone = lambda x, y, e: ici(x, y, fo("M-34 0 L-10 -100 H10 L34 0Z", "#FF6B2C") + fo("M-26 -34 L-19 -62 H19 L26 -34Z", "#fff") + bo(-50, -6, 100, 16, "#D9521B", 6), e)
    return (degrade("c", (0, "#5FB4E8"), (.6, "#CBEAF7"), (1, "#FFE9C4")),
            plein("url(#c)") + nuage(1240, 170, 1.2) + nuage(1700, 260, .9) + nuage(180, 260, .9) + "".join(bo(x, 860 - h, 100, h, "#A8C6DA", 4, .7) for x, h in ((700, 170), (820, 250), (1080, 190), (1640, 260), (1770, 180))) + grue + immeuble
            + crete(870, 16, 3, "#C79A63", rude=.3) + crete(960, 12, 8, "#AE8150", rude=.3) + cone(880, 1000, 1.2) + cone(1720, 1010, 1.4)
            + "".join(bo(1080 + i % 3 * 0 + j * 74 - (i % 2) * 34, 962 - i * 38, 70, 34, c, 4) for i in range(2) for j, c in enumerate(("#C4573A", "#D2684A")))
            + pantin(1430, 1046, 680, g=dict(main="ouverte", angle=-14), d=dict(angle=112, objet=cle), tete=-3, rire=True, chapeau=CASQUE, habits=gilet))


@scene("Lecture")
def _():
    r = random.Random(7)
    livres = ""
    for y in (170, 370, 570, 770):
        x = 96
        while x < 640:
            w, h = r.randint(22, 46), r.randint(96, 146)
            livres += bo(x, y - h + 10, w, h, r.choice(("#C4573A", "#E0A53F", "#3E8E7E", "#5B6BC0", "#A65B8E", "#D9CBB2", "#3C6E9E")), 4) + bo(x, y - h + 30, w, 8, "#fff", 0, .3)
            x += w + 4
        livres += bo(76, y + 10, 600, 20, "#6E4429")
    fenetre = bo(780, 130, 360, 420, "#5C3A26", 14) + bo(800, 150, 320, 380, "#13204A", 6) + ov(1040, 240, 44, 44, "#FFF2C6") + "".join(ov(r.uniform(810, 1110), r.uniform(160, 500), 2.4, 2.4, "#fff", .8) for _ in range(26)) + fo("M800 530 V460 Q880 410 960 456 T1120 440 V530Z", "#1E3264") + tr("M960 150 V530 M800 340 H1120", "#5C3A26", 12)
    fauteuil = fo("M-250 250 C-280 60 -190 -10 0 -10 C190 -10 280 60 250 250 L240 660 H-240Z", "#8E3B46") + bo(-330, 380, 130, 290, "#A64753", 56) + bo(200, 380, 130, 290, "#A64753", 56) + "".join(ov(x, y, 9, 9, "#6E2A34") for x in (-120, 0, 120) for y in (70, ))
    lampe = tr("M1760 960 V480", "#C99A3E", 12) + fo("M1670 500 L1712 360 H1808 L1850 500Z", "#FFE3A0") + ov(1760, 964, 80, 16, "#A87C2C")
    livre = fo("M0 398 Q-54 368 -122 384 V500 Q-54 486 0 512 Q54 486 122 500 V384 Q54 368 0 398Z", "#2F6FB0") + fo("M0 392 Q-54 362 -112 376 V488 Q-54 476 0 502 Q54 476 112 488 V376 Q54 362 0 392Z", "#FFF9EC") + tr("M0 392 V502", "#D8CDB8", 5) + bo(-1, 0, 0, 0, "none")
    couverture = fo("M0 398 Q-54 368 -122 384 V500 Q-54 486 0 512 Q54 486 122 500 V384 Q54 368 0 398Z", "#D8763A") + tr("M0 398 V512", "#A9551F", 8) + ov(62, 438, 22, 22, "#FFE3A0") + bo(-92, 416, 60, 10, "#FFE3A0", 5) + bo(-92, 438, 44, 10, "#FFE3A0", 5)
    lunettes = "".join(f'<circle cx="{x}" cy="203" r="54" fill="none" stroke="#F2B544" stroke-width="9"/>' for x in (-68, 68)) + tr("M-14 200 Q0 190 14 200", "#F2B544", 9)
    return (degrade("m", (0, "#3B2A44"), (1, "#4E3550")) + degrade("l", (0, "#FFD98Acc"), (.5, "#FFB45A55"), (1, "#FFB45A00"), rad=(1700, 460, 900)),
            plein("url(#m)") + bo(56, 40, 640, 860, "#4F301D", 12) + livres + fenetre + bo(0, 900, 1920, 180, "#7A4C2E") + "".join(bo(0, y, 1920, 4, "#5E3820") for y in (940, 1000)) + ov(1340, 1000, 520, 62, "#2F6F73") + ov(1340, 1000, 440, 46, "#3F8A8C")
            + ici(1340, 350, fauteuil) + lampe + plein("url(#l)")
            + pantin(1340, 1020, 620, g=dict(angle=-34), d=dict(angle=-34), tete=0, jambes=(10, 10), chapeau=lunettes, devant=couverture))


@scene("Super-héros")
def _():
    r = random.Random(21)
    def rangee(y, c, n, g):
        q, s, x = random.Random(g), "", -20
        while x < 1940:
            w, h = q.randint(80, 150), q.randint(120, 330)
            s += bo(x, y - h, w, h + 400, c, 4) + "".join(bo(x + 14 + i * 26, y - h + 20 + j * 34, 12, 18, "#FFD98A", 2, q.choice((.15, .5, .95)) * n) for i in range((w - 20) // 26) for j in range(h // 34 + 2))
            x += w + q.randint(4, 20)
        return s
    cape = fo("M-66 324 C-170 360 -330 470 -420 700 C-330 650 -290 740 -230 760 C-180 690 -120 720 -70 700 C0 640 60 560 66 324Z", "#D8323C") + fo("M-66 324 C-130 420 -230 540 -290 700 C-200 600 -110 520 -40 470Z", "#A9202B") + fo("M10 470 C-10 560 -60 640 -110 690 C-20 650 50 560 60 440Z", "#A9202B", .7)
    return (degrade("c", (0, "#0B1440"), (.6, "#2E3C8F"), (1, "#7A5BB8")) + degrade("l", (0, "#FFF6D8"), (.25, "#FFF6D866"), (1, "#FFF6D800"), rad=(560, 300, 520)),
            plein("url(#c)") + etoiles(150, 8, 700) + ov(560, 300, 130, 130, "#FFF3CF") + plein("url(#l)") + "".join(ov(x, y, q, q, "#EBDCAE", .6) for x, y, q in ((520, 260, 24), (600, 330, 34), (560, 380, 14)))
            + rangee(900, "#26327A", .5, 3) + nuage(980, 760, 1.3, .25) + rangee(1010, "#141C4E", 1, 9)
            + "".join(tr(d, "#fff", 8, .4) for d in ("M860 960 L1010 800", "M960 1010 L1090 870", "M800 860 L920 730"))
            + pantin(1330, 860, 560, g=dict(angle=-22), d=dict(angle=132), rire=True, tete=-8, jambes=(-4, 14), tour=30, ombre=0, dos=cape,
                     habits=bo(-120, 440, 240, 22, "#FFC629") + bo(-20, 434, 40, 34, "#FFF", 8) + bo(-11, 441, 22, 20, "#D8323C", 4) + bo(-120, 462, 240, 60, "#D8323C"),
                     devant=fo("M-78 318 Q0 366 78 318 L72 344 Q0 386 -72 344Z", "#D8323C") + ov(0, 360, 15, 15, "#FFC629")))


@scene("Peinture")
def _():
    toile = bo(330, 210, 640, 470, "#F7F3EA", 6) + '<g transform="translate(350 230) scale(.3125 .398)"><clipPath id="t"><rect width="1920" height="1080"/></clipPath><g clip-path="url(#t)">' + plein("#8FD3F0") + ov(1420, 260, 130, 130, "#FFE07A") + nuage(500, 260, 1.6) + crete(620, 120, 6, "#FFB08A", rude=.3) + crete(760, 90, 15, "#8E7BE0", rude=.3) + crete(900, 60, 22, "#4FB58B", rude=.3) + '</g></g>'
    chevalet = tr("M650 130 L650 210 M480 680 L400 1010 M820 680 L900 1010 M650 690 V960", "#A8683A", 24) + bo(300, 680, 700, 30, "#8A5530", 8)
    pinceau = ici(0, 0, bo(-7, -120, 14, 190, "#C98B55", 7) + bo(-11, -148, 22, 34, "#B8C4CF", 4) + fo("M-13 -146 Q-18 -180 2 -204 Q18 -176 13 -146Z", "#FF6F91"), 1, 38)
    palette = fo("M-150 -26 C-150 -96 70 -104 78 -20 C82 40 10 26 0 40 C-20 84 -150 60 -150 -26Z", "#D9A066") + ov(-24, 6, 16, 13, "#7C5630") + "".join(ov(x, y, 17, 14, c) for x, y, c in ((-116, -20, "#FF6F91"), (-88, -52, "#FFC629"), (-44, -66, "#4FB58B"), (4, -58, "#4C8BF5"), (42, -30, "#8E7BE0"), (-104, 20, "#fff")))
    r = random.Random(6)
    taches = "".join(ov(r.uniform(60, 1860), r.uniform(1010, 1070), q := r.uniform(8, 30), q * .4, r.choice(("#FF6F91", "#FFC629", "#4FB58B", "#4C8BF5", "#8E7BE0")), .85) for _ in range(26))
    return (degrade("c", (0, "#FFF7EC"), (1, "#F6E3D0")) + degrade("l", (0, "#FFFFFFcc"), (1, "#FFFFFF00"), rad=(1500, 120, 900)),
            plein("url(#c)") + bo(1130, 70, 640, 430, "#fff", 10) + bo(1150, 90, 600, 390, "#BFE6F7") + nuage(1300, 250, .9) + nuage(1600, 180, .7) + fo("M1150 480 V420 Q1300 350 1450 410 T1750 390 V480Z", "#A6D9A0") + tr("M1450 90 V480", "#fff", 16) + plein("url(#l)")
            + bo(0, 960, 1920, 120, "#D8B48C") + bo(0, 956, 1920, 10, "#BE966B") + taches + chevalet + toile
            + pantin(1330, 1040, 680, g=dict(angle=84, objet=ici(0, 0, pinceau)), d=dict(angle=58, objet=ici(66, -6, palette)), tete=-5, chapeau=BERET,
                     habits=bo(-120, 300, 240, 230, "#FFF") + tr("M-120 336 H120 M-120 372 H120 M-120 408 H120 M-120 444 H120 M-120 480 H120", "#3C56A6", 13)))


@scene("Pluie")
def _():
    r = random.Random(31)
    maisons = ""
    for i, (c, h) in enumerate((("#9A5A4C", 470), ("#B8745A", 540), ("#8C6A62", 450), ("#A8604E", 520), ("#C08A6A", 480), ("#93584C", 550), ("#B07060", 460))):
        x, y = i * 280 - 20, 900 - h
        maisons += bo(x, y, 272, h, c) + fo(f"M{x - 8} {y} L{x + 136} {y - 120} L{x + 280} {y}Z", "#4C4658") + "".join(bo(x + a, y + b, 66, 92, "#FFE3A0" if r.random() < .6 else "#6D7F96", 5) + tr(f"M{x + a + 33} {y + b} v92", "#F3EBDD", 5) for a in (44, 162) for b in (50, 190)) + bo(x + 104, y + h - 130, 66, 130, r.choice(("#2F6F73", "#8E3B46", "#3C56A6")), 6)
    pluie = "".join(tr(f"M{x:.0f} {y:.0f} l-10 {l:.0f}", "#DDF0FF", 3, .55) for x, y, l in ((r.uniform(0, 1940), r.uniform(-20, 1020), r.uniform(22, 46)) for _ in range(210)))
    flaque = lambda x, y, a: ov(x, y, a, a * .14, "#8FB4CC", .75) + f'<ellipse cx="{x}" cy="{y}" rx="{a * .55}" ry="{a * .07}" fill="none" stroke="#fff" stroke-width="3" opacity=".7"/>'
    parapluie = ici(0, 0, tr("M0 40 V-470", "#5B4636", 12) + tr("M0 40 q0 26 -24 22", "#5B4636", 12) + "".join(fo(f"M{a} -355 Q{(a + b) / 2} -395 {b} -355 Q{b * .62} -520 0 -550 Q{a * .62} -520 {a} -355Z", c) for a, b, c in ((-300, -180, "#FFC629"), (-180, -60, "#FFF4D2"), (-60, 60, "#FFC629"), (60, 180, "#FFF4D2"), (180, 300, "#FFC629"))) + tr("M0 -550 V-574", "#5B4636", 10), 1, -9)
    cire = bo(-120, 300, 240, 230, "#FFC629") + tr("M0 320 V500", "#D99A0C", 6) + "".join(ov(20, y, 7, 7, "#fff") for y in (450, 480))
    return (degrade("c", (0, "#5C7288"), (1, "#A9BCCB")) + degrade("s", (0, "#6E7C8C"), (1, "#4C5968")),
            plein("url(#c)") + nuage(300, 120, 1.9, .5, "#D4DEE8") + nuage(1000, 90, 2.1, .45, "#D4DEE8") + nuage(1700, 130, 1.8, .5, "#D4DEE8") + maisons + plein("#54708a33") + bo(0, 900, 1920, 180, "url(#s)") + bo(0, 896, 1920, 12, "#B9C5D0")
            + flaque(380, 980, 210) + flaque(900, 1030, 170) + flaque(1330, 1030, 300) + pluie
            + pantin(1330, 1040, 620, g=dict(main="ouverte", angle=-46), d=dict(angle=104, objet=parapluie), rire=True, tete=3, habits=cire, ombre=.25,
                     devant=fo("M-80 318 Q0 362 80 318 L88 344 Q0 388 -88 344Z", "#E8AE12"))
            + "".join(tr(f"M{x} {y} q{a} -34 {a * 1.7} -10", "#E6F5FF", 6, .8) for x, y, a in ((1180, 1036, -22), (1480, 1036, 22), (1160, 1050, -34), (1500, 1050, 34))))


@scene("Football")
def _():
    r = random.Random(14)
    public = "".join(ov(x + r.uniform(-6, 6), y + r.uniform(-4, 4), 11, 12, r.choice(("#F2C230", "#D8323C", "#1E1E26", "#F5E9DC", "#5B79C9", "#F2C230", "#D8323C")), .8) for y in range(300, 600, 27) for x in range(0, 1930, 28))
    projo = lambda x: tr(f"M{x} 300 V120", "#8FA0B5", 12) + bo(x - 80, 50, 160, 80, "#5A6B80", 10) + "".join(ov(x - 54 + i * 36, 72 + j * 36, 12, 12, "#FFFBE0") for i in range(4) for j in range(2)) + ov(x, 90, 190, 150, "#FFFBE0", .16)
    ballon = ov(0, 0, 58, 58, "#fff") + fo("M0 -24 L23 -7 L14 20 H-14 L-23 -7Z", "#1E2630") + "".join(f'<path d="M0 -58 Q12 -57 22 -53 L13 -43 H-13 L-22 -53 Q-12 -57 0 -58Z" fill="#1E2630" transform="rotate({a})"/>' for a in range(36, 396, 72)) + "".join(f'<path d="M0 -24 V-44" stroke="#1E2630" stroke-width="4" transform="rotate({a})"/>' for a in range(0, 360, 72))
    but = tr("M170 860 V470 H760 V860", "#fff", 18) + tr(" ".join(f"M{x} 480 V850" for x in range(200, 760, 40)) + " " + " ".join(f"M180 {y} H750" for y in range(510, 860, 40)), "#fff", 3, .55)
    maillot = bo(-120, 300, 240, 230, "#D8323C") + bo(-120, 462, 240, 60, "#1E1E26") + bo(-120, 300, 240, 34, "#1E1E26") + bo(-120, 334, 240, 12, "#F2C230")
    return (degrade("c", (0, "#14235C"), (1, "#3E63B8")) + degrade("g", (0, "#3FA85A"), (1, "#2C8246")),
            plein("url(#c)") + bo(0, 280, 1920, 330, "#2A3558") + public + bo(0, 610, 1920, 70, "#1C2747") + "".join(bo(40 + i * 320, 624, 290, 42, c, 6) for i, c in enumerate(("#F2C230", "#2FD3B8", "#D8323C", "#F5E9DC", "#2FD3B8", "#F2C230"))) + projo(240) + projo(960) + projo(1680)
            + bo(0, 680, 1920, 400, "url(#g)") + "".join(bo(x, 680, 160, 400, "#fff", 0, .06) for x in range(0, 1920, 320)) + tr("M0 860 H1920", "#fff", 8, .8) + but
            + "".join(tr(d, "#fff", 8, .55) for d in ("M1010 760 L1130 830", "M990 830 L1110 880", "M1050 700 L1150 780")) + ici(920, 690, ballon, 1.15, 14)
            + pantin(1400, 1040, 660, g=dict(main="ouverte", angle=-24), d=dict(angle=74), rire=True, tete=-4, jambes=(44, 2), tour=5, habits=maillot))


@scene("Ski")
def _():
    baton = bo(-7, -40, 14, 250, "#39434F", 7) + ov(0, 176, 26, 9, "#E2574C") + bo(-10, -50, 20, 60, "#E2574C", 8)
    skis = "".join(ici(x, y, fo("M-176 6 H150 Q186 4 204 -26 L214 -20 Q196 22 152 22 H-176Z", c), 1) for x, y, c in ((40, 632, "#7B5BD6"), (-46, 646, "#9A7BF0")))
    masque = fo("M-128 66 Q0 26 128 66 L124 116 Q86 138 48 116 Q0 96 -48 116 Q-86 138 -124 116Z", "#FFF") + fo("M-114 74 Q0 38 114 74 L110 108 Q82 122 52 104 Q0 84 -52 104 Q-82 122 -110 108Z", "#FF9F55") + fo("M-90 74 L-60 66 L-82 108 L-104 104Z", "#fff", .5)
    r = random.Random(3)
    return (degrade("c", (0, "#3E9BE0"), (.7, "#CDEBFA")) + degrade("n", (0, "#FFFFFF"), (1, "#D3E6F5")),
            plein("url(#c)") + ov(420, 190, 74, 74, "#FFF6CF") + ov(420, 190, 130, 130, "#FFF6CF", .35) + nuage(900, 210, 1) + nuage(1720, 160, 1.1)
            + fo("M-20 760 L240 380 L400 560 L640 250 L900 600 L1090 420 L1400 740 L1640 400 L1960 700 V1080 H-20Z", "#8DB7D8") + fo("M640 250 L540 380 L600 420 L650 370 L700 430 L748 396Z M240 380 L170 482 L232 508 L270 466 L330 480Z M1640 400 L1556 502 L1630 540 L1680 488 L1744 498Z M1090 420 L1020 486 L1080 520 L1150 482Z", "#fff")
            + crete(760, 40, 5, "#E8F3FB", rude=.3) + foret(26, 800, 150, "#2F6B62", 8, (1000, 1720)) + fo("M-20 700 C400 740 900 860 1940 1010 V1100 H-20Z", "url(#n)") + tr("M-20 760 C400 800 800 880 1120 938 M-20 800 C400 836 800 906 1110 960", "#BFD6E8", 7)
            + "".join(sapin(x, y, h, c) for x, y, h, c in ((160, 960, 330, "#256056"), (380, 1010, 240, "#2F7568"), (1810, 1040, 330, "#256056")))
            + "".join(ov(1010 - i * 26 + r.uniform(-20, 20), 930 - r.uniform(0, 90), q := r.uniform(8, 26), q, "#fff", .85) for i in range(16))
            + pantin(1350, 960, 600, g=dict(angle=36, objet=ici(0, 0, baton, 1, 24)), d=dict(angle=36, objet=ici(0, 0, baton, 1, 24)), rire=True, tete=-4, tour=9, ombre=.25, chapeau=TUQUE + ici(0, 0, masque), dos=skis,
                     habits=bo(-120, 300, 240, 230, "#3C56A6") + bo(-120, 400, 240, 26, "#FFF") + bo(-120, 426, 240, 14, "#FFC629"), devant=echarpe("#E2574C", "#FFF"))
            + "".join(ov(r.uniform(0, 1920), r.uniform(0, 1080), 4, 4, "#fff", .8) for _ in range(90)))


scenes.installe(SCENES, degrade, plein, crete, etoiles, foret, sapin, nuage, tr, fo, bo, ov, ici, echarpe)


FILTRES = ''.join(f'<filter id="{n}" {z}>{f}</filter>' for n, z, f in (
    ("flou8", 'x="-50%" y="-50%" width="200%" height="200%"', '<feGaussianBlur stdDeviation="8"/>'), ("flou60", 'x="-50%" y="-50%" width="200%" height="200%"', '<feGaussianBlur stdDeviation="60"/>'),
    # en coordonnées fixes : un trait bien droit n'a pas de hauteur, et disparaîtrait
    ("lueur", 'filterUnits="userSpaceOnUse" x="-600" y="-600" width="3200" height="2400"',
     '<feGaussianBlur stdDeviation="9" result="f"/><feMerge><feMergeNode in="f"/><feMergeNode in="f"/><feMergeNode in="SourceGraphic"/></feMerge>')))


POLICE = f'@font-face{{font-family:"ExoPix";font-weight:500 700;src:url("data:font/ttf;base64,{base64.b64encode((ICI.parent / "partage/fonts/truetype/pixel-os/Exo2-Bold.ttf").read_bytes()).decode()}")}}'


def fabrique(nom):
    defs, dessin = SCENES[nom]()
    with tempfile.TemporaryDirectory() as t:
        page, image = Path(t, "p.html"), Path(t, "p.png")
        page.write_text(f'<style>{POLICE}*{{margin:0}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><defs>{defs}{FILTRES}</defs>{dessin}</svg>', "utf-8")
        subprocess.run([os.environ.get("CHROMIUM", "chromium"), "--headless", "--no-sandbox", "--hide-scrollbars", "--force-device-scale-factor=1.3333334",
                        "--window-size=1920,1080", f"--user-data-dir={t}/profil", f"--screenshot={image}", page.as_uri()], check=True, capture_output=True, timeout=60)
        i = Image.open(image).convert("RGB")
        assert i.width >= 2560 and i.height >= 1440, (nom, i.size)
        i.crop((0, 0, 2560, 1440)).save(SORTIE / f"{nom}.jpg", quality=88, optimize=True, progressive=False)


if __name__ == "__main__":
    SORTIE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as e:
        list(e.map(fabrique, sys.argv[1:] or SCENES))
    noms = {f: n for f, n in scenes.FAMILLES.items()}
    sobres = ["Pixels", "Collines", "Terrils", "Vagues", "Aurore", "Uni"]
    ranges = {n for l in noms.values() for n in l} | set(sobres)
    noms = {"Pix en action": [n for n in SCENES if n not in ranges and not n.endswith(" nuit")], **noms, "Paysages et couleurs": sobres}
    (SORTIE / "familles.txt").write_text("".join(f"{f}|{n}\n" for f, l in noms.items() for n in l), "utf-8")  # lu par les Réglages
    # Versions floutées et assombries, derrière la grille des applications. En 4/3, étirées sur la largeur :
    # elles couvrent ainsi tous les écrans, le flou cache la déformation.
    (SORTIE / "flous").mkdir(exist_ok=True)
    for f in [SORTIE.parent / "fond.jpg", *SORTIE.glob("*.jpg")]:
        i = Image.open(f).convert("RGB").resize((960, 720)).filter(ImageFilter.GaussianBlur(26))
        Image.blend(i, Image.new("RGB", i.size, "#1A222C"), 0.62).save(SORTIE / "flous" / f.name, quality=90)
