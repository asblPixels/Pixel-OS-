#!/usr/bin/env python3
"""Fonds d'écran avec Pix : chaque scène est un dessin SVG, photographié par Chromium en 2560 x 1440.
Usage : CHROMIUM=chemin python3 bureau/sources/fonds.py [scène…]   (besoin : Chromium et pillow)"""
import base64, io, math, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageFilter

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


FILTRES = ''.join(f'<filter id="{n}" x="-50%" y="-50%" width="200%" height="200%">{f}</filter>' for n, f in {
    "flou8": '<feGaussianBlur stdDeviation="8"/>', "flou60": '<feGaussianBlur stdDeviation="60"/>',
    "lueur": '<feGaussianBlur stdDeviation="9" result="f"/><feMerge><feMergeNode in="f"/><feMergeNode in="f"/><feMergeNode in="SourceGraphic"/></feMerge>'}.items())


def fabrique(nom):
    defs, dessin = SCENES[nom]()
    with tempfile.TemporaryDirectory() as t:
        page, image = Path(t, "p.html"), Path(t, "p.png")
        page.write_text(f'<style>*{{margin:0}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><defs>{defs}{FILTRES}</defs>{dessin}</svg>', "utf-8")
        subprocess.run([os.environ.get("CHROMIUM", "chromium"), "--headless", "--no-sandbox", "--hide-scrollbars", "--force-device-scale-factor=1.3333334",
                        "--window-size=1920,1080", f"--user-data-dir={t}/profil", f"--screenshot={image}", page.as_uri()], check=True, capture_output=True, timeout=60)
        i = Image.open(image).convert("RGB")
        assert i.width >= 2560 and i.height >= 1440, (nom, i.size)
        i.crop((0, 0, 2560, 1440)).save(SORTIE / f"{nom}.jpg", quality=88, optimize=True, progressive=False)


if __name__ == "__main__":
    SORTIE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as e:
        list(e.map(fabrique, sys.argv[1:] or SCENES))
    # Versions floutées et assombries, derrière la grille des applications. En 4/3, étirées sur la largeur :
    # elles couvrent ainsi tous les écrans, le flou cache la déformation.
    (SORTIE / "flous").mkdir(exist_ok=True)
    for f in [SORTIE.parent / "fond.jpg", *SORTIE.glob("*.jpg")]:
        i = Image.open(f).convert("RGB").resize((960, 720)).filter(ImageFilter.GaussianBlur(26))
        Image.blend(i, Image.new("RGB", i.size, "#1A222C"), 0.62).save(SORTIE / "flous" / f.name, quality=90)
