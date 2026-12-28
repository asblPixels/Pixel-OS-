"""Cinquante fonds de plus, rangés par famille : le logo, le cyberpunk, Pixelle, la Belgique, et Pix avec Pixelle.
Chaque scène rend (définitions, dessin), comme dans fonds.py qui les fabrique. FAMILLES donne leur ordre dans les Réglages."""
import math, random
from famille import BOURGMESTRE, CANNE, burger, gobelet, grospix
from pantin import pantin

FAMILLES = {}
TURQ, NUIT, ROSE = "#2FD3B8", "#2B333D", "#FF4FA3"


def installe(SCENES, degrade, plein, crete, etoiles, foret, sapin, nuage, tr, fo, bo, ov, ici, echarpe):
    def scene(famille, nom):
        def pose(f): FAMILLES.setdefault(famille, []).append(nom); SCENES[nom] = f; return f
        return pose

    # --- Les outils

    def texte(x, y, s, t, c, ancre="middle", gras=700, espace=0, plus=""):
        return f'<text x="{x}" y="{y}" font-family="ExoPix" font-weight="{gras}" font-size="{t}" fill="{c}" text-anchor="{ancre}" letter-spacing="{espace}" {plus}>{s}</text>'
    def logo(cx, cy, t, a, b, plus=""):
        """Les deux carrés du logo, dans leurs vraies proportions."""
        e = t / 140
        return f'<g transform="translate({cx - 70 * e} {cy - 74 * e}) scale({e})" {plus}><rect y="48" width="96" height="96" rx="20" fill="{a}"/><rect x="108" y="4" width="32" height="40" rx="10" fill="{b}"/></g>'
    def contour(cx, cy, t, a, b, l):
        e = t / 140
        return f'<g transform="translate({cx - 70 * e} {cy - 74 * e}) scale({e})" fill="none" stroke-width="{l / e}"><rect y="48" width="96" height="96" rx="20" stroke="{a}"/><rect x="108" y="4" width="32" height="40" rx="10" stroke="{b}"/></g>'
    def g(s, plus): return f'<g {plus}>{s}</g>'
    def neon(s, o=1): return g(s, f'filter="url(#lueur)" opacity="{o}"')
    def flou(s, o=1): return g(s, f'filter="url(#flou60)" opacity="{o}"')
    def biais(nom, *arrets):
        return f'<linearGradient id="{nom}" x1="0" y1="0" x2="1" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in arrets) + '</linearGradient>'
    def coeur(x, y, e, c, o=1, a=0): return ici(x, y, fo("M0 34 C-60 -8 -44 -46 -20 -42 Q-6 -40 0 -24 Q6 -40 20 -42 C44 -46 60 -8 0 34Z", c, o), e, a)
    def etoile(x, y, r, c, o=1, a=0):
        p = " ".join(f"{(r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5):.1f},{-(r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5):.1f}" for i in range(10))
        return ici(x, y, f'<polygon points="{p}" fill="{c}" stroke="{c}" stroke-width="{r * .18:.1f}" stroke-linejoin="round" opacity="{o}"/>', 1, a)
    def eclat(x, y, r, c="#fff", o=1): return fo(f"M{x} {y - r} Q{x + r * .12} {y - r * .12} {x + r} {y} Q{x + r * .12} {y + r * .12} {x} {y + r} Q{x - r * .12} {y + r * .12} {x - r} {y} Q{x - r * .12} {y - r * .12} {x} {y - r}Z", c, o)
    def seme(n, graine, f, x=(0, 1920), y=(0, 1080)):
        r = random.Random(graine)
        return "".join(f(r.uniform(*x), r.uniform(*y), r) for _ in range(n))
    def ballon(x, y, c, e=1): return ici(x, y, tr("M0 70 q-14 60 6 120 t-4 110", "#ffffff", 3, .7) + ov(0, 0, 54, 66, c) + ov(-18, -24, 12, 18, "#fff", .4) + fo("M-9 74 L0 62 L9 74Z", c), e)
    def lampions(y, creux, graine, couleurs):
        r = random.Random(graine)
        p = lambda x: y + creux * math.sin(math.pi * ((x % 640) / 640))
        return tr("M0 %d " % y + " ".join(f"L{x} {p(x):.0f}" for x in range(0, 1961, 40)), "#2B2236", 4) + "".join(ov(x, p(x) + 18, 26, 26, c, .28) + ov(x, p(x) + 18, 12, 15, c) for x in range(40, 1920, 80) for c in [r.choice(couleurs)])
    def cote(couleur="#FF7DB2", vif="#FF4FA3"):  # une jupe à volants
        return fo("M-100 440 Q0 480 100 440 L150 540 Q124 562 98 544 Q72 568 48 550 Q22 572 0 552 Q-22 572 -48 550 Q-72 568 -98 544 Q-124 562 -150 540Z", couleur) + fo("M-100 438 Q0 480 100 438 L104 456 Q0 500 -104 456Z", vif)
    def chapeau_fete(c, c2): return ici(0, 60, fo("M-62 0 L0 -168 L62 0 Q0 22 -62 0Z", c) + fo("M-44 -48 L-34 -76 Q8 -58 32 -82 L42 -54 Q4 -28 -44 -48Z", c2) + ov(0, -170, 20, 20, c2))
    def visiere(c): return fo("M-140 158 Q0 134 140 158 L132 222 Q0 252 -132 222Z", c, .5) + tr("M-140 158 Q0 134 140 158 L132 222 Q0 252 -132 222Z", c, 7) + tr("M-108 176 L-60 170", "#fff", 7, .8)
    def veste(fond, lisere): return fo("M-130 300 H-26 Q-40 400 -22 520 H-130Z M130 300 H26 Q40 400 22 520 H130Z", fond) + tr("M-26 300 Q-40 400 -22 520 M26 300 Q40 400 22 520 M-120 448 H-30 M120 448 H30", lisere, 7)
    def confettis(n, graine, couleurs=("#FF4FA3", "#2FD3B8", "#FFC629", "#7C6BFF", "#FF8A3D")):
        return seme(n, graine, lambda x, y, r: f'<rect x="{x:.0f}" y="{y:.0f}" width="{r.uniform(8, 18):.0f}" height="{r.uniform(6, 12):.0f}" rx="2" fill="{r.choice(couleurs)}" transform="rotate({r.uniform(0, 180):.0f} {x:.0f} {y:.0f})"/>')

    def ville(graine, c1, c2, teintes, sol=860):
        """Une rue de nuit : trois rangs d'immeubles, fenêtres et enseignes, reflets au sol."""
        r, s = random.Random(graine), ""
        for rang, (c, haut, o) in enumerate(((c1, (420, 760), .5), (c2, (260, 600), 1))):
            x = -30
            while x < 1940:
                w, h = r.randint(110, 210), r.randint(*haut)
                s += bo(x, sol - h, w, h, c)
                s += "".join(bo(x + 14 + i * 24, sol - h + 24 + j * 30, 12, 14, r.choice(teintes), 1, r.choice((.12, .3, .75)) * o) for i in range((w - 22) // 24) for j in range(h // 30 - 1) if r.random() < .42)
                if rang and r.random() < .75:
                    t = r.choice(teintes); hx, hy = x + r.randint(10, 40), sol - h + r.randint(30, 80)
                    s += neon(bo(hx, hy, 34, r.randint(110, 190), "#0B0820", 8) + f'<rect x="{hx}" y="{hy}" width="34" height="140" rx="8" fill="none" stroke="{t}" stroke-width="4"/>' + "".join(bo(hx + 10, hy + 16 + k * 28, 14, 14, t, 3) for k in range(4)))
                x += w + r.randint(0, 14)
        sol_ = bo(0, sol, 1920, 1080 - sol, "#0D0A24") + g("".join(bo(r.uniform(0, 1900), sol + 4, r.uniform(10, 60), r.uniform(60, 210), r.choice(teintes), 6, .3) for _ in range(34)), 'filter="url(#flou8)"') + tr(f"M0 {sol} H1920", teintes[0], 4, .8)
        return s + sol_
    def bruine(n, graine, c="#BFE9FF"): return seme(n, graine, lambda x, y, r: tr(f"M{x:.0f} {y:.0f} l-7 {r.uniform(18, 44):.0f}", c, 2.5, .4), y=(-20, 1060))
    CYBER = ("#FF2E97", "#22E6FF", "#B14BFF", "#FFE14D")
    def ciel_cyber(a="#0A0626", b="#3B0F5C", c="#C2257E"): return degrade("c", (0, a), (.55, b), (.85, c), (1, c))

    # --- Le logo et le nom

    @scene("Pixel OS", "Logo néon")
    def _():
        briques = "".join(bo(x * 122 - (y % 2) * 61, y * 46, 116, 40, "#1C1730" if (x * 7 + y * 3) % 5 else "#231C3C", 4) for y in range(24) for x in range(17))
        return (degrade("l", (0, "#2FD3B877"), (1, "#2FD3B800"), rad=(960, 440, 760)) + degrade("m", (0, "#FF4FA355"), (1, "#FF4FA300"), rad=(1120, 330, 520)),
                plein("#120E22") + briques + plein("url(#l)") + plein("url(#m)") + neon(contour(960, 410, 380, "#7DFFE9", "#FF86C3", 13)) + contour(960, 410, 380, "#fff", "#fff", 4)
                + neon(texte(960, 820, "PIXEL OS", 150, "none", espace=22, plus='stroke="#7DFFE9" stroke-width="6"')) + texte(960, 820, "PIXEL OS", 150, "none", espace=22, plus='stroke="#fff" stroke-width="2"'))

    @scene("Pixel OS", "Logo verre")
    def _():
        return (biais("c", (0, "#3B2C9E"), (.5, "#B2479A"), (1, "#FF9A5A")) + biais("v", (0, "#ffffffcc"), (.5, "#ffffff33"), (1, "#ffffff77")) + biais("w", (0, "#E9FFFA"), (1, "#2FD3B8")),
                plein("url(#c)") + flou(ov(420, 260, 330, 260, "#2FD3B8") + ov(1500, 820, 420, 300, "#FFD35A") + ov(1300, 180, 280, 220, "#FF4FA3"), .8) + flou(logo(980, 640, 560, "#1a0f45", "#1a0f45"), .45)
                + logo(960, 540, 540, "url(#v)", "url(#w)") + contour(960, 540, 540, "#ffffffaa", "#ffffffcc", 4) + tr("M790 470 Q770 540 790 620", "#fff", 12, .55))

    def sobre(nuit):
        a, b, f1, f2 = (("#E9EDF1", TURQ, "#1B2430", "#0E151E") if nuit else (NUIT, TURQ, "#FFFFFF", "#DFEAF1"))
        return (biais("c", (0, f1), (1, f2)) + degrade("l", (0, "#2FD3B844"), (1, "#2FD3B800"), rad=(1500, 900, 900)),
                plein("url(#c)") + plein("url(#l)") + logo(690, 540, 230, a, b) + texte(860, 588, "Pixel OS", 150, a, "start", 600))
    scene("Pixel OS", "Logo simple")(lambda: sobre(False))
    SCENES["Logo simple nuit"] = lambda: sobre(True)

    @scene("Pixel OS", "Logo or")
    def _():
        rais = "".join(f'<path d="M960 500 L{960 + 1600 * math.cos(a):.0f} {500 + 1600 * math.sin(a):.0f} L{960 + 1600 * math.cos(a + .045):.0f} {500 + 1600 * math.sin(a + .045):.0f}Z" fill="#E8C46A" opacity=".07"/>' for a in (i * math.pi / 24 for i in range(48)))
        return (biais("o", (0, "#FFF2C0"), (.35, "#D9A441"), (.6, "#FBE39A"), (1, "#A9701E")) + degrade("l", (0, "#5A431A88"), (1, "#0c0a0800"), rad=(960, 460, 800)),
                plein("#0C0B0D") + plein("url(#l)") + rais + logo(960, 430, 350, "url(#o)", "url(#o)") + texte(960, 800, "PIXEL OS", 116, "url(#o)", espace=34) + tr("M620 860 H1300", "url(#o)", 3)
                + bo(620, 859, 680, 3, "#D9A441") + seme(46, 5, lambda x, y, r: eclat(x, y, r.uniform(4, 13), "#FBE39A", r.uniform(.3, .9))))

    @scene("Pixel OS", "Logo mosaïque")
    def _():
        r, s, c = random.Random(17), "", 48
        for y in range(23):
            for x in range(40):
                grand, petit = 13 <= x < 21 and 9 <= y < 17, 22 <= x < 25 and 5 <= y < 8
                f = r.choice(("#2FD3B8", "#4FE0C8", "#22BFA5")) if petit else r.choice(("#F4F7FA", "#FFFFFF", "#E3EAF1")) if grand else r.choice(("#1C3C5A", "#22496B", "#28567C", "#1F6070", "#2A6F7D", "#35407E", "#44509A"))
                s += bo(x * c + 3, y * c - 9, c - 6, c - 6, f, 9, 1 if grand or petit else r.uniform(.55, 1))
        return "", plein("#12253A") + s

    @scene("Pixel OS", "Logo rétro")
    def _():
        bandes = "".join(bo(0, 640 + i * i * 6, 1920, 5 + i * 2, "#1B0B3B", 0) for i in range(9))
        ombres = "".join(texte(960 + i * 3, 600 + i * 3, "PIXEL OS", 270, c, espace=6) for i, c in reversed(list(enumerate(["#FF4FA3"] * 5 + ["#7A2BD8"] * 7))))
        return (degrade("c", (0, "#1B0B3B"), (.6, "#5A1E8C"), (1, "#FF6B8B")) + degrade("s", (0, "#FFE36E"), (1, "#FF4F7B")) + degrade("t", (0, "#FFFFFF"), (.5, "#8FF4FF"), (.52, "#2B3FBF"), (1, "#FF9AE0")),
                plein("url(#c)") + etoiles(120, 4, 500) + ov(960, 520, 400, 400, "url(#s)") + '<clipPath id="r"><circle cx="960" cy="520" r="401"/></clipPath>' + g(bandes, 'clip-path="url(#r)"') + ombres + texte(960, 600, "PIXEL OS", 270, "url(#t)", espace=6) + logo(960, 270, 150, "#fff", TURQ)
                + seme(9, 2, lambda x, y, r: eclat(x, y, r.uniform(16, 40)), (300, 1650), (180, 640)) + "".join(tr(f"M{960 + i * 90} 940 L{960 + i * 330} 1080", "#8FF4FF", 3, .7) for i in range(-9, 10)) + "".join(tr(f"M0 {y} H1920", "#8FF4FF", 3, .7) for y in (940, 962, 994, 1040)))

    @scene("Pixel OS", "Logo papier")
    def _():
        c = ("#FFE9D2", "#FFC9A8", "#FF9F8A", "#E8708A", "#A94C8F", "#5C3A86", "#2B2A63")
        s = plein(c[0])
        for i, f in enumerate(c[1:], 1):
            e, r = 1500 - i * 190, random.Random(i)
            pts = [(960 + (e * .86 * (1 + r.uniform(-.07, .07))) * math.cos(a), 540 + (e * .54 * (1 + r.uniform(-.07, .07))) * math.sin(a)) for a in (k * math.pi / 7 for k in range(14))]
            d = "M%.0f %.0f " % ((pts[-1][0] + pts[0][0]) / 2, (pts[-1][1] + pts[0][1]) / 2) + " ".join("Q%.0f %.0f %.0f %.0f" % (*pts[k], (pts[k][0] + pts[(k + 1) % 14][0]) / 2, (pts[k][1] + pts[(k + 1) % 14][1]) / 2) for k in range(14)) + "Z"
            s += g(ici(0, 14, fo(d, "#2B1040", .35)), 'filter="url(#flou8)"') + fo(d, f)
        return "", s + g(logo(960, 552, 210, "#140d38", "#140d38"), 'filter="url(#flou8)" opacity=".5"') + logo(960, 536, 210, "#FFE9D2", TURQ)

    @scene("Pixel OS", "Logo cubes")
    def _():
        def cube(x, y, t, a, b, c): return fo(f"M{x} {y} l{t} {t / 2} l{-t} {t / 2} l{-t} {-t / 2}Z", a) + fo(f"M{x - t} {y + t / 2} l{t} {t / 2} v{t * 1.1} l{-t} {-t / 2}Z", b) + fo(f"M{x + t} {y + t / 2} l{-t} {t / 2} v{t * 1.1} l{t} {-t / 2}Z", c)
        fond = "".join(cube(x * 160 + (y % 2) * 80 - 40, y * 124 - 160, 80, "#24425F", "#1A3049", "#14263B") for y in range(12) for x in range(14))
        return (degrade("l", (0, "#2FD3B866"), (1, "#0d1a2a00"), rad=(960, 520, 800)),
                plein("#14263B") + fond + plein("url(#l)") + cube(880, 400, 250, "#FFFFFF", "#CBD6E2", "#A9B8C8") + cube(1240, 250, 92, "#8DF5E3", TURQ, "#17907C"))

    @scene("Pixel OS", "Logo géant")
    def _():
        return (biais("c", (0, "#0FA58E"), (1, "#0A5E6E")), plein("url(#c)") + bo(-260, 330, 1000, 1000, "#0B7F75", 210) + bo(870, -120, 340, 420, "#5FF0D8", 106) + texte(1810, 830, "Pixel", 330, "#fff", "end") + texte(1810, 1010, "OS", 200, "#0B4A55", "end"))

    @scene("Pixel OS", "Logo irisé")
    def _():
        voiles = "".join(f'<path d="M-50 {y} C400 {y - 260} 700 {y + 260} 1100 {y - 40} S1700 {y - 220} 1980 {y + 60} V{y + 190} C1650 {y - 60} 1400 {y + 180} 1080 {y + 130} S380 {y + 20} -50 {y + 220}Z" fill="{c}" opacity=".55"/>' for y, c in ((180, "#8FE9FF"), (330, "#C6A8FF"), (500, "#FFA8D8"), (660, "#FFE0A0"), (820, "#A2F5DB")))
        return (biais("c", (0, "#F4F0FF"), (1, "#E4FBFF")) + biais("i", (0, "#6BE7FF"), (.35, "#A98BFF"), (.65, "#FF86C8"), (1, "#FFC46B")),
                plein("url(#c)") + flou(voiles, .95) + g(voiles, 'opacity=".45"') + logo(960, 520, 400, "url(#i)", "#fff") + contour(960, 520, 400, "#fff", "url(#i)", 7))

    @scene("Pixel OS", "Logo planète")
    def _():
        return (degrade("c", (0, "#060A1C"), (1, "#1D1450")) + degrade("n", (0, "#2FD3B899"), (1, "#2FD3B800"), rad=(700, 760, 760)) + degrade("m", (0, "#FF4FA366"), (1, "#FF4FA300"), rad=(1500, 260, 640)) + biais("p", (0, "#EAF6FF"), (.5, "#7FA6D6"), (1, "#26386E")),
                plein("url(#c)") + plein("url(#n)") + plein("url(#m)") + etoiles(300, 23) + g(ov(960, 640, 640, 120, "none") + '<ellipse cx="930" cy="610" rx="600" ry="120" fill="none" stroke="#BFF7EC" stroke-width="14" opacity=".8"/>', 'transform="rotate(-14 930 610)"')
                + logo(960, 540, 470, "url(#p)", TURQ) + g('<path d="M330 610 A600 120 0 0 0 1530 610" fill="none" stroke="#BFF7EC" stroke-width="14"/><path d="M290 610 A640 146 0 0 0 1570 610" fill="none" stroke="#FF9AD0" stroke-width="5"/>', 'transform="rotate(-14 930 610)"'))

    @scene("Pixel OS", "Logo confettis")
    def _():
        r = random.Random(8); F = ("#FF6F91", "#FFC629", "#2FD3B8", "#7C6BFF", "#FF9F55")
        formes = seme(110, 8, lambda x, y, q: "" if 470 < x < 1450 and 300 < y < 780 else q.choice((lambda c: ov(x, y, 24, 24, c), lambda c: f'<circle cx="{x}" cy="{y}" r="22" fill="none" stroke="{c}" stroke-width="10"/>', lambda c: ici(x, y, fo("M0 -30 L28 22 H-28Z", c), 1, q.uniform(0, 360)), lambda c: tr(f"M{x} {y} q14 -28 28 0 t28 0 t28 0", c, 9), lambda c: ici(x, y, logo(0, 0, 66, NUIT, c), 1, q.uniform(-30, 30))))(q.choice(F)))
        return "", plein("#FFF8EC") + formes + logo(690, 540, 200, NUIT, TURQ) + texte(840, 585, "Pixel OS", 138, NUIT, "start")

    # --- Cyberpunk

    @scene("Cyberpunk", "Rue néon")
    def _():
        return (ciel_cyber(), plein("url(#c)") + ov(1400, 330, 220, 220, "#FF7AB8", .5) + ville(3, "#1D1147", "#120B33", CYBER) + neon(texte(480, 330, "PIXEL", 130, "none", plus='stroke="#22E6FF" stroke-width="6"')) + bruine(150, 6)
                + pantin(1340, 1040, 660, g=dict(main="ouverte", angle=-8), d=dict(angle=-24), tete=-3, habits=veste("#1A1433", "#22E6FF"), chapeau=visiere("#FF2E97")))

    @scene("Cyberpunk", "Bar à nouilles")
    def _():
        bol = fo("M-84 -20 H84 Q78 56 34 60 H-34 Q-78 56 -84 -20Z", "#E23B6D") + ov(0, -20, 84, 20, "#FFE7B8") + tr("M-50 -22 q16 -14 32 0 t32 0 t32 0", "#E9B65A", 7) + ov(30, -30, 18, 11, "#fff") + ov(30, -30, 8, 6, "#FFB02E") + tr("M-20 -52 q-12 -20 0 -40 M16 -56 q-12 -20 0 -40", "#fff", 6, .7)
        etal = bo(180, 330, 900, 60, "#E23B6D", 8) + "".join(fo(f"M{180 + i * 100} 390 h100 v70 q-50 44 -100 0Z", "#FFF" if i % 2 else "#E23B6D") for i in range(9)) + bo(200, 460, 860, 330, "#2A1740") + bo(160, 780, 940, 40, "#7A4A2C", 8) + bo(190, 820, 880, 210, "#4B2A4E") + "".join(ov(x, 560, 34, 42, "#FF9F3D") + ov(x, 560, 60, 66, "#FF9F3D", .25) + bo(x - 14, 510, 28, 10, "#3a1a2a") for x in (300, 480, 780, 960)) + "".join(bo(x, 720, 70, 60, c, 14) for x, c in ((420, "#22E6FF"), (520, "#FFE14D"), (720, "#FF2E97")))
        return (ciel_cyber(), plein("url(#c)") + ville(12, "#1D1147", "#120B33", CYBER, 900) + etal + neon(texte(630, 300, "NOUILLES 24H", 96, "none", espace=6, plus='stroke="#FFE14D" stroke-width="5"')) + bruine(110, 9)
                + pantin(1400, 1046, 640, g=dict(main="ouverte", angle=10), d=dict(angle=52, objet=ici(10, -30, bol)), rire=True, qui="pixelle", habits=veste("#251040", "#FF2E97")))

    @scene("Cyberpunk", "Toits néon")
    def _():
        antenne = tr("M300 830 V420 M300 470 L240 540 M300 470 L360 540 M250 560 H350", "#3A2A70", 10) + neon(ov(300, 416, 10, 10, "#FF2E97"))
        return (ciel_cyber("#070B2B", "#1C2B78", "#7A3FD0"), plein("url(#c)") + etoiles(120, 6, 500) + ov(860, 330, 190, 190, "#BFEFFF") + ov(860, 330, 260, 260, "#8FD8FF", .2) + ville(8, "#141B55", "#0D1140", CYBER, 940) + fo("M-20 830 H1940 V1100 H-20Z", "#0A0C2C") + bo(0, 818, 1920, 26, "#2A2F78") + tr("M0 820 H1920", "#22E6FF", 5) + antenne
                + bo(500, 720, 180, 100, "#151A4E", 8) + "".join(bo(516, 740 + i * 22, 148, 10, "#2A2F78") for i in range(4))
                + pantin(1130, 1030, 520, g=dict(angle=-22), d=dict(main="ouverte", angle=20), habits=veste("#1A1433", "#22E6FF"), chapeau=visiere("#22E6FF")) + pantin(1560, 1030, 520, g=dict(main="ouverte", angle=4), d=dict(angle=-22), rire=True, cle="q", qui="pixelle", habits=veste("#251040", "#FF2E97")))

    @scene("Cyberpunk", "Pirate gentil")
    def _():
        r = random.Random(2)
        def ecran(x, y, w, h, c): return bo(x - 10, y - 10, w + 20, h + 20, "#1A2036", 14) + bo(x, y, w, h, "#06121C", 6) + "".join(bo(x + 20 + r.choice((0, 0, 26, 52)), y + 22 + i * 24, r.uniform(40, w * .6), 9, r.choice((c, c, "#fff", "#FFE14D")), 4, .85) for i in range(int((h - 30) // 24)))
        pluie = seme(420, 5, lambda x, y, q: bo(x // 28 * 28, y // 26 * 26, 14, 14, "#2FFFB0", 3, q.uniform(.05, .4)))
        return (degrade("l", (0, "#2FFFB044"), (1, "#2FFFB000"), rad=(1340, 600, 760)), plein("#050B14") + pluie + plein("url(#l)") + ecran(150, 230, 470, 300, "#2FFFB0") + ecran(680, 300, 330, 230, "#22E6FF") + ecran(250, 600, 360, 230, "#FF2E97") + ecran(680, 600, 400, 230, "#2FFFB0") + bo(80, 870, 1060, 34, "#1E2740", 8)
                + pantin(1410, 1030, 660, g=dict(angle=-60), d=dict(angle=-60), chapeau=visiere("#2FFFB0"), habits=bo(-130, 300, 260, 240, "#22283F"), devant=ici(0, 0, bo(-120, 452, 240, 92, "#39435F", 14) + "".join(bo(-104 + i * 27, 464 + j * 24, 20, 17, "#2FFFB0", 4, .9 if (i + j) % 3 else .4) for i in range(8) for j in range(3)))))

    @scene("Cyberpunk", "Planche volante")
    def _():
        planche = neon(bo(-190, 650, 380, 26, "#22E6FF", 13)) + bo(-200, 636, 400, 26, "#2A1F5E", 13) + tr("M-170 649 H170", "#FF2E97", 5) + "".join(fo(f"M{x - 26} 672 L{x} 790 L{x + 26} 672Z", "#22E6FF", .4) for x in (-120, 120))
        lignes = "".join(neon(tr(f"M{x} {y} H{x + l}", c, 6), .8) for x, y, l, c in ((60, 380, 520, "#22E6FF"), (300, 470, 420, "#FF2E97"), (100, 560, 640, "#B14BFF"), (420, 650, 380, "#22E6FF"), (160, 730, 560, "#FF2E97")))
        return (ciel_cyber("#0A0626", "#2A0F6C", "#0FA0C2"), plein("url(#c)") + ville(21, "#1D1147", "#120B33", CYBER, 930) + lignes
                + pantin(1330, 830, 580, g=dict(main="ouverte", angle=-34), d=dict(main="ouverte", angle=24), rire=True, jambes=(8, 8), tour=13, ombre=0, dos=planche, habits=veste("#1A1433", "#FFE14D"), chapeau=visiere("#FFE14D")))

    @scene("Cyberpunk", "Métro néon")
    def _():
        rame = bo(-40, 330, 1260, 520, "#2B2360", 60) + bo(-40, 400, 1200, 26, "#22E6FF") + "".join(bo(60 + i * 290, 460, 230, 180, "#0E2B4A", 22) + bo(60 + i * 290, 460, 230, 180, "#FFE9A8", 22, .92) for i in range(4)) + bo(-40, 700, 1240, 18, "#FF2E97") + bo(1130, 740, 60, 34, "#FFF6C8", 12)
        return (degrade("c", (0, "#130B34"), (1, "#28165E")), plein("url(#c)") + "".join(bo(x, 0, 24, 900, "#1B1148") for x in range(60, 1920, 240)) + "".join(neon(bo(x, 90, 170, 14, "#B7F4FF", 7)) for x in range(100, 1920, 320)) + rame + bo(0, 860, 1920, 220, "#1A1140") + neon(tr("M0 866 H1920", "#FFE14D", 8)) + neon(texte(1540, 270, "BOUSSU-CENTRAL", 70, "none", plus='stroke="#FF2E97" stroke-width="4"'))
                + pantin(1500, 1046, 620, g=dict(main="ouverte"), d=dict(angle=-18), qui="pixelle", tete=4, habits=veste("#251040", "#22E6FF"), chapeau=visiere("#22E6FF")))

    @scene("Cyberpunk", "Terril néon")
    def _():
        def terril(x, y, w, h, c, l): return fo(f"M{x - w} {y} L{x - 40} {y - h} Q{x} {y - h - 26} {x + 40} {y - h} L{x + w} {y}Z", c) + neon(tr(f"M{x - w} {y} L{x - 40} {y - h} Q{x} {y - h - 26} {x + 40} {y - h} L{x + w} {y}", l, 5)) + "".join(tr(f"M{x - w * k / 6:.0f} {y - h * (1 - k / 6):.0f} H{x + w * k / 6:.0f}", l, 2, .4) for k in range(1, 6))
        chassis = neon(tr("M820 860 L880 430 H960 L1040 860 M850 640 H1000 M838 740 H1018 M862 540 H980 M850 640 L980 540 M838 740 L1000 640 M920 430 L1120 860", "#FFE14D", 7) + '<circle cx="920" cy="400" r="58" fill="none" stroke="#FFE14D" stroke-width="8"/>' + tr("M862 400 H978 M920 342 V458 M879 359 L961 441 M961 359 L879 441", "#FFE14D", 4))
        return (ciel_cyber("#090524", "#4A1170", "#FF5C8A"), plein("url(#c)") + etoiles(160, 9, 560) + ov(1210, 560, 200, 200, "#FFB36B") + "".join(bo(980, 590 + i * 34, 460, 8 + i * 2, "#A32B78", 0) for i in range(5)) + terril(420, 860, 520, 480, "#1A0E40", "#22E6FF") + terril(1640, 860, 460, 380, "#20104A", "#FF2E97") + chassis + bo(0, 860, 1920, 220, "#0E0728")
                + "".join(tr(f"M{960 + i * 70} 860 L{960 + i * 260} 1080", "#B14BFF", 3, .7) for i in range(-14, 15)) + "".join(tr(f"M0 {y} H1920", "#B14BFF", 3, .7) for y in (862, 888, 926, 980, 1050)) + pantin(1400, 1030, 520, g=dict(main="ouverte"), d=dict(angle=-20), chapeau=visiere("#22E6FF"), habits=veste("#1A1433", "#FF2E97")))

    @scene("Cyberpunk", "Duo néon")
    def _():
        anneau = neon('<circle cx="1180" cy="480" r="390" fill="none" stroke="#FF2E97" stroke-width="12"/><circle cx="1180" cy="480" r="350" fill="none" stroke="#22E6FF" stroke-width="7"/>')
        return (degrade("c", (0, "#0B0630"), (1, "#3A0D62")) + degrade("l", (0, "#FF2E9755"), (1, "#FF2E9700"), rad=(1180, 480, 700)), plein("url(#c)") + plein("url(#l)") + "".join(neon(tr(f"M{x} 0 L{x - 260} 1080", c, 4), .4) for x, c in ((260, "#22E6FF"), (440, "#FF2E97"), (640, "#B14BFF"), (1900, "#22E6FF"))) + anneau + bo(0, 930, 1920, 150, "#0B0626") + neon(tr("M0 932 H1920", "#22E6FF", 5))
                + pantin(980, 1030, 600, g=dict(main="ouverte"), d=dict(angle=-14), rire=True, habits=veste("#1A1433", "#22E6FF"), chapeau=visiere("#22E6FF")) + pantin(1420, 1030, 600, g=dict(angle=-14), d=dict(main="ouverte"), cle="q", qui="pixelle", habits=veste("#251040", "#FF2E97"), chapeau=visiere("#FF2E97")))

    # --- Pixelle

    def petales(n, graine, c=("#FFC1DC", "#FFA3CB", "#FFE1EE")): return seme(n, graine, lambda x, y, r: ici(round(x), round(y), fo("M0 -12 C12 -8 10 10 0 13 C-10 10 -12 -8 0 -12Z", r.choice(c), r.uniform(.6, 1)), round(r.uniform(.7, 1.5), 2), round(r.uniform(0, 360))))

    @scene("Pixelle", "Cerisiers")
    def _():
        def houppe(x, y, q): return seme(46, round(x), lambda a, b, r: ov(x + (a - 960) * q / 960, y + (b - 540) * q * .6 / 540, r.uniform(26, 60) * q / 260, r.uniform(24, 52) * q / 260, r.choice(("#FFB3D3", "#FF97C2", "#FFD0E4", "#FFC1DC"))))
        arbre = tr("M300 960 C330 760 250 640 330 470 M318 700 C400 620 480 600 560 500 M300 640 C240 560 180 540 120 470", "#7A4A52", 34) + houppe(340, 380, 300) + houppe(570, 450, 210) + houppe(130, 440, 210)
        return (degrade("c", (0, "#BFE3FF"), (1, "#FFE6F1")), plein("url(#c)") + ov(1500, 230, 90, 90, "#fff", .8) + fo("M700 760 L1050 380 Q1100 350 1150 380 L1500 760Z", "#B9B6E6") + fo("M950 490 L1050 380 Q1100 350 1150 380 L1250 490 L1190 470 L1140 520 L1090 474 L1030 520 L1000 476Z", "#fff") + crete(790, 30, 3, "#CDE7B6", rude=.3) + crete(890, 24, 7, "#A9D59A", rude=.3) + arbre + petales(90, 3)
                + pantin(1330, 1020, 640, g=dict(main="ouverte", angle=-30), d=dict(main="ouverte", angle=-10), rire=True, tete=4, qui="pixelle", devant=cote("#FFFFFF", "#FF97C2")))

    @scene("Pixelle", "Cœurs")
    def _():
        return (biais("c", (0, "#FFD5E8"), (1, "#FF9CC8")), plein("url(#c)") + seme(70, 4, lambda x, y, r: coeur(round(x), round(y), round(r.uniform(.5, 2.4), 2), r.choice(("#fff", "#FF6FAE", "#FFE6F1", "#FF4F93")), round(r.uniform(.35, .9), 2), round(r.uniform(-25, 25)))) + coeur(1330, 560, 11.5, "#fff", .85) + coeur(1330, 560, 10.4, "#FF7DB2")
                + pantin(1330, 1020, 640, g=dict(angle=-58), d=dict(angle=-58), qui="pixelle", devant=coeur(0, 446, 2.1, "#FF2E74") + ov(-26, 420, 10, 7, "#fff", .7)))

    @scene("Pixelle", "Château de nuages")
    def _():
        tour = lambda x, y, w, h, c: bo(x, y, w, h, c) + fo(f"M{x - 16} {y} L{x + w / 2} {y - w * 1.25} L{x + w + 16} {y}Z", "#8E7BE8") + bo(x + w / 2 - 14, y + 40, 28, 48, "#7A5FC0", 14) + tr(f"M{x + w / 2} {y - w * 1.25} v-46", "#fff", 5) + fo(f"M{x + w / 2} {y - w * 1.25 - 46} l46 14 l-46 16Z", "#FF6FAE")
        chateau = tour(330, 420, 110, 380, "#FFE6F4") + tour(700, 420, 110, 380, "#FFE6F4") + tour(500, 300, 140, 500, "#FFF3FA") + bo(380, 560, 380, 260, "#FFDCEE") + "".join(bo(384 + i * 54, 536, 34, 30, "#FFDCEE") for i in range(7)) + fo("M510 820 V720 Q570 640 630 720 V820Z", "#C77BB8")
        arc = "".join(f'<path d="M-60 {900} A{900 - i * 34} {760 - i * 34} 0 0 1 {1740 - i * 68 + i * 34} 900" fill="none" stroke="{c}" stroke-width="35" opacity=".55"/>' for i, c in enumerate(("#FF8FB8", "#FFC08A", "#FFE88A", "#9FE8B8", "#8FD0FF", "#C3A6FF")))
        return (degrade("c", (0, "#A9C8FF"), (.6, "#F3CFFF"), (1, "#FFE3EF")), plein("url(#c)") + arc + chateau + "".join(nuage(x, y, e, 1, c) for x, y, e, c in ((200, 860, 1.8, "#fff"), (560, 900, 2, "#FFF0F8"), (900, 870, 1.7, "#fff"), (1250, 1010, 2.6, "#FFF0F8"), (1680, 990, 2.4, "#fff"), (300, 1040, 2.6, "#FFF6FB"), (780, 1050, 2.6, "#fff"), (1500, 220, 1, "#fff"))) + seme(30, 5, lambda x, y, r: eclat(x, y, r.uniform(8, 22), o=.9), y=(40, 700))
                + pantin(1400, 1000, 600, g=dict(main="ouverte"), d=dict(angle=100, objet=tr("M0 60 V-70", "#FFE08A", 10) + etoile(0, -100, 40, "#FFD23F")), rire=True, qui="pixelle", noeud=False, chapeau=ici(0, 66, fo("M-74 0 L-86 -84 L-40 -40 L0 -108 L40 -40 L86 -84 L74 0 Q0 -26 -74 0Z", "#FFD23F") + ov(0, -104, 10, 10, "#FF4F93") + ov(-84, -84, 9, 9, "#FF4F93") + ov(84, -84, 9, 9, "#FF4F93") + ov(0, -34, 13, 16, "#7C6BFF")), devant=cote("#D9B8FF", "#A97BF0")))

    @scene("Pixelle", "Bonbons")
    def _():
        def sucette(x, y, r, c, h): return bo(x - 9, y, 18, h, "#fff", 9) + ov(x, y, r, r, c) + tr("M" + " ".join(f"{x + r * .9 * k / 60 * math.cos(k * .28):.0f} {y + r * .9 * k / 60 * math.sin(k * .28):.0f}" for k in range(61)), "#fff", r * .16)
        def bonbon(x, y, c, a, e=1): return ici(x, y, fo("M-46 0 L-92 -34 L-84 0 L-92 34Z M46 0 L92 -34 L84 0 L92 34Z", c, .8) + ov(0, 0, 52, 38, c) + tr("M-22 -32 Q-6 0 -22 32 M14 -36 Q30 0 14 36", "#fff", 8, .85), e, a)
        return (degrade("c", (0, "#CFF3FF"), (1, "#FFE3F2")), plein("url(#c)") + nuage(500, 180, 1.3, .9, "#FFD0E6") + nuage(1650, 220, 1.2, .9, "#FFD0E6") + crete(800, 50, 3, "#FFB8D9", rude=.3) + crete(910, 34, 6, "#B7F0DC", rude=.3) + sucette(220, 560, 120, "#FF6FAE", 400) + sucette(480, 660, 90, "#7C9BFF", 320) + sucette(720, 590, 104, "#FFB23F", 380) + sucette(1790, 620, 96, "#4FD8B8", 360)
                + bonbon(350, 990, "#FF8A5C", -14) + bonbon(620, 1010, "#9A7BFF", 12) + bonbon(930, 980, "#FF5C93", -8) + pantin(1330, 1030, 640, g=dict(angle=90, objet=ici(0, 0, sucette(0, -120, 62, "#FF4F93", 190))), d=dict(main="ouverte"), rire=True, qui="pixelle", devant=cote("#FFE58A", "#FFB23F")))

    @scene("Pixelle", "Ballerine")
    def _():
        rideau = "".join(fo(f"M{x} 0 H{x + 84} Q{x + 92} 540 {x + 70} 960 H{x + 10} Q{x - 8} 540 {x} 0Z", c) for x, c in [(i * 80 - 10, "#C92F62" if i % 2 else "#B02454") for i in range(5)] + [(1540 + i * 80, "#C92F62" if i % 2 else "#B02454") for i in range(5)]) + bo(0, 0, 1920, 90, "#B02454") + "".join(fo(f"M{i * 160} 80 h160 q-80 110 -160 0Z", "#D9456F") for i in range(12))
        tutu = fo("M-196 470 Q-100 402 0 428 Q100 402 196 470 Q214 500 168 508 Q120 526 84 508 Q42 532 0 512 Q-42 532 -84 508 Q-120 526 -168 508 Q-214 500 -196 470Z", "#FFD3E6") + fo("M-150 462 Q0 408 150 462 Q80 498 0 484 Q-80 498 -150 462Z", "#FFB0D2")
        return (degrade("c", (0, "#3A1238"), (1, "#7A2A5E")) + degrade("l", (0, "#FFF2FACC"), (1, "#FFF2FA00"), rad=(1130, 860, 620)), plein("url(#c)") + fo("M1060 0 H1200 L1560 960 H700Z", "#fff", .12) + rideau + bo(0, 900, 1920, 180, "#8A5530") + "".join(bo(0, y, 1920, 4, "#6E4124") for y in (940, 990, 1040)) + ov(1130, 980, 440, 60, "#FFE9F4", .5) + seme(26, 7, lambda x, y, r: eclat(x, y, r.uniform(6, 18), "#FFE3F1"), (560, 1500), (120, 800))
                + pantin(1130, 1010, 660, g=dict(main="ouverte", angle=24), d=dict(main="ouverte", angle=-28), rire=True, tete=-5, jambes=(-3, 34), qui="pixelle", devant=tutu, habits=bo(-120, 300, 240, 200, "#FF97C2")))

    @scene("Pixelle", "Goûter")
    def _():
        def cupcake(x, y, c, e=1): return ici(x, y, fo("M-46 0 H46 L34 70 H-34Z", "#E9A06B") + tr("M-24 4 L-18 66 M0 4 V66 M24 4 L18 66", "#C97F4C", 4) + ov(0, -8, 56, 26, c) + ov(0, -34, 40, 24, c) + ov(0, -56, 22, 18, c) + ov(0, -76, 11, 11, "#E2314F"), e)
        gateau = bo(330, 640, 360, 150, "#FFD9A8", 18) + bo(330, 640, 360, 60, "#FF8FBE", 18) + "".join(ov(350 + i * 40, 700, 18, 26, "#FF8FBE") for i in range(9)) + bo(390, 520, 240, 124, "#FFE7C2", 16) + bo(390, 520, 240, 46, "#fff", 16) + "".join(ov(410 + i * 40, 566, 16, 22, "#fff") for i in range(6)) + "".join(bo(x, 450, 12, 72, c, 5) + fo(f"M{x + 6} 416 q14 20 0 32 q-14 -12 0 -32Z", "#FFB23F") for x, c in ((450, "#7C9BFF"), (504, "#4FD8B8"), (558, "#FF6FAE"))) + ov(510, 794, 230, 18, "#E3EAF3")
        tasse = bo(-40, -34, 80, 74, "#fff", 18) + tr("M38 -16 q34 0 30 24 q-4 22 -34 18", "#fff", 11) + coeur(0, 4, .5, "#FF4F93") + tr("M-12 -52 q-10 -18 0 -34 M12 -52 q-10 -18 0 -34", "#fff", 6, .8)
        return (degrade("c", (0, "#FFE9F3"), (1, "#FFD0E4")), plein("url(#c)") + "".join(bo(x, 0, 60, 780, "#FFDDEB") for x in range(0, 1920, 120)) + "".join(fo(f"M{i * 150} 0 h150 l-75 96Z", c) for i, c in enumerate(("#FF97C2", "#fff", "#B7A2FF", "#fff", "#8FE3D0", "#fff", "#FFD07A", "#fff") * 2))
                + pantin(1360, 1040, 640, g=dict(main="ouverte"), d=dict(angle=76, objet=ici(26, -14, tasse)), rire=True, qui="pixelle") + bo(0, 792, 900, 40, "#C98B55", 10) + bo(80, 832, 40, 248, "#A8683A") + bo(780, 832, 40, 248, "#A8683A") + gateau + cupcake(200, 722, "#B7A2FF") + cupcake(800, 722, "#8FE3D0"))

    @scene("Pixelle", "Licorne")
    def _():
        corne = fo("M-22 0 L0 -130 L22 0Z", "#FFD98A") + tr("M-17 -26 L17 -40 M-12 -56 L12 -70 M-8 -84 L7 -95", "#E9A93F", 6)
        crin = "".join(tr(f"M{x} {y} q-60 40 -40 130 t-50 120", c, 30) for x, y, c in ((-120, 70, "#8FD0FF"), (-104, 60, "#C3A6FF"), (-88, 52, "#FF9CC8")))
        oreilles = "".join(fo(f"M{c * 84} 64 L{c * 116} -20 L{c * 138} 96Z", "#fff") + fo(f"M{c * 96} 62 L{c * 114} 10 L{c * 126} 82Z", "#FFB8D9") for c in (-1, 1))
        return (degrade("c", (0, "#8E8BFF"), (.5, "#E7A8F5"), (1, "#FFD8C2")), plein("url(#c)") + etoiles(140, 5, 700) + "".join(tr(f"M-40 {760 + i * 32} C500 {300 + i * 32} 900 {980 + i * 32} 1960 {420 + i * 32}", c, 33, .8) for i, c in enumerate(("#FF8FB8", "#FFC08A", "#FFE88A", "#9FE8B8", "#8FD0FF", "#C3A6FF"))) + "".join(nuage(x, y, e, .95) for x, y, e in ((250, 1000, 2.4), (760, 1040, 2.2), (1700, 1030, 2.6), (1240, 1060, 2))) + seme(16, 9, lambda x, y, r: etoile(round(x), round(y), r.uniform(12, 28), "#FFF1A8", 1, r.uniform(0, 70)), y=(60, 520))
                + pantin(1330, 960, 620, g=dict(main="ouverte"), d=dict(main="ouverte"), rire=True, jambes=(14, 14), qui="pixelle", noeud=False, ombre=0, dos=crin, chapeau=oreilles + ici(0, 58, corne)))

    @scene("Pixelle", "Papillons")
    def _():
        def pap(x, y, c, e, a): return ici(round(x), round(y), fo("M0 0 C-20 -60 -90 -70 -80 -14 C-76 16 -30 14 0 0Z M0 0 C20 -60 90 -70 80 -14 C76 16 30 14 0 0Z", c) + fo("M0 0 C-60 6 -70 56 -34 54 C-14 52 -4 24 0 0Z M0 0 C60 6 70 56 34 54 C14 52 4 24 0 0Z", c, .75) + ov(-52, -26, 12, 12, "#fff", .7) + ov(52, -26, 12, 12, "#fff", .7) + tr("M0 -24 V30 M0 -24 q-8 -16 -18 -20 M0 -24 q8 -16 18 -20", "#4B2B5E", 6), round(e, 2), round(a))
        def fleur(x, y, q): c = q.choice(("#FF7DB2", "#fff", "#C3A6FF", "#FFC46B")); return ici(round(x), round(y), tr("M0 0 V90", "#5BAA6A", 7) + "".join(ov(22 * math.cos(k * 1.257), 22 * math.sin(k * 1.257), 16, 16, c) for k in range(5)) + ov(0, 0, 12, 12, "#FFD34D"), round(q.uniform(.8, 1.5), 2))
        return (degrade("c", (0, "#D8F0FF"), (1, "#FFF3E0")) + degrade("h", (0, "#BDE8A8"), (1, "#7CC98A")), plein("url(#c)") + ov(420, 230, 100, 100, "#FFE9A0") + crete(740, 60, 9, "#D3EFC0", rude=.3) + crete(850, 30, 4, "url(#h)", rude=.3) + seme(60, 8, fleur, y=(880, 1040)) + seme(12, 15, lambda x, y, r: pap(x, y, r.choice(("#FF6FAE", "#8E7BFF", "#4FC3F7", "#FFB23F")), r.uniform(.5, 1.2), r.uniform(-30, 30)), (120, 1060), (180, 760)) + pap(1700, 330, "#FF6FAE", 1.1, 16) + pap(1640, 560, "#8E7BFF", .8, -12)
                + pantin(1330, 1030, 640, g=dict(main="ouverte", angle=-34), d=dict(main="ouverte", angle=-6), tete=5, qui="pixelle", noeud=False, chapeau="".join(ici(x, y, "".join(ov(20 * math.cos(k * 1.257), 20 * math.sin(k * 1.257), 15, 15, c) for k in range(5)) + ov(0, 0, 11, 11, "#FFD34D")) for x, y, c in ((-112, 82, "#fff"), (-62, 58, "#FF7DB2"), (0, 50, "#C3A6FF"), (62, 58, "#FFC46B"), (112, 82, "#fff"))), devant=cote("#CFF5D8", "#7CC98A")))

    @scene("Pixelle", "Boule à facettes")
    def _():
        boule = tr("M560 0 V170", "#fff", 5) + ov(560, 310, 146, 146, "#E9D3FF") + f'<clipPath id="b"><circle cx="560" cy="310" r="146"/></clipPath>' + g("".join(bo(414 + i * 30, 164 + j * 30, 27, 27, random.Random(i * 31 + j).choice(("#fff", "#FFB0DA", "#C3A6FF", "#9FE3FF", "#FF7DB2")), 3) for i in range(10) for j in range(10)), 'clip-path="url(#b)"')
        rais = "".join(fo(f"M560 310 L{560 + 1900 * math.cos(a):.0f} {310 + 1900 * math.sin(a):.0f} L{560 + 1900 * math.cos(a + .1):.0f} {310 + 1900 * math.sin(a + .1):.0f}Z", c, .16) for a, c in ((i * .314, ("#fff", "#FF9CE0", "#9FE3FF")[i % 3]) for i in range(20)))
        dalles = "".join(fo(f"M{960 + (i - 6) * 130} 830 h130 L{960 + (i - 5) * 300} 1080 h-300Z", ("#FF4FA3", "#A05CFF", "#4FC3F7")[i % 3], .8) for i in range(12)) + tr("M0 900 H1920 M0 975 H1920", "#fff", 4, .5)
        return (degrade("c", (0, "#4A0F6E"), (1, "#E0408F")), plein("url(#c)") + rais + dalles + boule + seme(30, 3, lambda x, y, r: eclat(x, y, r.uniform(8, 24), o=.85), y=(40, 760))
                + pantin(1340, 1030, 660, g=dict(angle=-20), d=dict(main="ouverte", angle=-6), rire=True, tete=-6, jambes=(4, 18), qui="pixelle", devant=cote("#FFE14D", "#FF8A3D"), chapeau="".join(ici(x, 203, etoile(0, 0, 58, "#FF2E97") + etoile(0, 0, 42, "#3B0A4E")) for x in (-68, 68)) + tr("M-20 200 H20", "#FF2E97", 9)))

    # --- La Belgique

    def pierre(nuit=False):
        a, b, c = ("#38456B", "#2C3758", "#232C4A") if nuit else ("#E3D3B4", "#CDB993", "#B39D76")
        mur = "".join(bo(x * 214 - (y % 2) * 107, y * 92, 208, 86, a if (x * 5 + y * 3) % 4 else b, 5) for y in range(12) for x in range(11))
        niche = bo(960, 180, 70, 640, b) + bo(1670, 180, 70, 640, b) + "".join(bo(x, y, 110, 34, a, 5) for x in (940, 1650) for y in (150, 790)) + fo("M1030 820 V420 A320 300 0 0 1 1670 420 V820Z", c) + "".join(tr(f"M1350 420 L{1350 - 318 * math.cos(k):.0f} {420 - 298 * math.sin(k):.0f}", b, 9) for k in (i * math.pi / 10 for i in range(1, 10))) + tr("M1030 820 V420 A320 300 0 0 1 1670 420 V820", a, 24) + fo("M1290 84 L1350 40 L1410 84 L1396 146 H1304Z", a)
        return plein(c) + mur + niche
    def bassin(nuit=False):
        a, b = ("#4A5985", "#36426A") if nuit else ("#EADCC0", "#C6B189")
        return bo(1190, 790, 320, 50, a, 10) + bo(1220, 836, 260, 90, b) + fo("M880 910 H1820 Q1800 1050 1660 1080 H1040 Q900 1050 880 910Z", b) + bo(860, 890, 980, 44, a, 20) + ov(1350, 912, 450, 13, "#5FD9E8")
    def jet(cx=1346, y=672, c=("#2FD3B8", "#5FE8F5", "#A8F7FF", "#ffffff"), portee=330):
        r = random.Random(5)
        return "".join(bo(cx - 10 - portee * t + r.uniform(-7, 7) * (1 + t), y - 70 * t * 2.2 + 392 * t * t + r.uniform(-7, 7) * (1 + t), q, q, r.choice(c), q / 4, .95) for t in (i / 84 for i in range(85)) for q in [r.uniform(12, 22)]) + "".join(bo(cx - 20 - portee + r.uniform(-70, 50), 905 - r.uniform(0, 66), 13, 13, r.choice(c), 3, .9) for _ in range(20))
    def manneken(nuit=False, plus="", jetc=None, voile="", **k):
        a = dict(g=dict(angle=-14), d=dict(angle=-62), rire=True, tete=-5, tour=-3, ombre=.3); a.update(k)
        return pierre(nuit) + bassin(nuit) + voile + pantin(1350, 806, 540, **a) + (jet(c=jetc) if jetc else jet()) + plus

    @scene("Belgique", "Manneken-Pix")
    def _(): return "", manneken()

    @scene("Belgique", "Manneken-Pix la nuit")
    def _():
        return (degrade("l", (0, "#FFE08A66"), (1, "#FFE08A00"), rad=(1350, 500, 640)), manneken(True, voile=plein("url(#l)")) + "".join(tr(f"M{x} 300 V170 h60", "#1B2340", 12) + bo(x - 34, 300, 68, 90, "#FFE9A8", 12) + ov(x, 345, 130, 130, "#FFE08A", .22) for x in (330, 760)))

    @scene("Belgique", "Manneken-Pix cyber")
    def _():
        return ("", manneken(True, chapeau=visiere("#FF2E97"), habits=veste("#1A1433", "#22E6FF"), jetc=("#FF2E97", "#22E6FF", "#FFE14D", "#B14BFF"), voile=plein("#5A0FA055")) + neon(tr("M1030 820 V420 A320 300 0 0 1 1670 420 V820", "#FF2E97", 10)) + neon(tr("M860 912 H1840", "#22E6FF", 8)) + neon(texte(460, 420, "MANNEKEN", 130, "none", plus='stroke="#22E6FF" stroke-width="6"')) + neon(texte(460, 580, "PIX", 170, "none", espace=20, plus='stroke="#FF2E97" stroke-width="7"')))

    @scene("Belgique", "Manneken-Pix supporter")
    def _():
        drapeaux = "".join(fo(f"M{i * 128} {60 + 40 * math.sin(i * .9):.0f} h112 l-56 110Z", ("#1E1E26", "#FFD21F", "#E2314F")[i % 3]) for i in range(15)) + tr("M0 60 " + " ".join(f"L{i * 128} {60 + 40 * math.sin(i * .9):.0f}" for i in range(16)), "#5C4A33", 5)
        bob = fo("M-120 76 Q-104 -36 0 -36 Q104 -36 120 76 Q0 40 -120 76Z", "#FFD21F") + fo("M-120 76 Q-114 20 -84 -8 Q-60 30 -52 56Z", "#1E1E26") + fo("M120 76 Q114 20 84 -8 Q60 30 52 56Z", "#E2314F") + fo("M-150 104 Q0 34 150 104 L120 70 Q0 30 -120 70Z", "#1E1E26")
        return "", manneken(chapeau=bob, devant=fo("M-74 316 Q0 356 74 316 L84 340 Q0 386 -84 340Z", "#1E1E26") + fo("M-70 326 Q0 366 70 326 L74 334 Q0 374 -74 334Z", "#FFD21F") + fo("M34 352 L70 342 L88 440 L52 448Z", "#E2314F")) + drapeaux

    @scene("Belgique", "Manneken-Pix en roi")
    def _():
        couronne = ici(0, 74, fo("M-104 0 L-116 -92 L-58 -48 L0 -120 L58 -48 L116 -92 L104 0 Q0 -36 -104 0Z", "#FFD23F") + "".join(ov(x, y, 12, 12, c) for x, y, c in ((-114, -94, "#E2314F"), (0, -120, "#2FD3B8"), (114, -94, "#E2314F"), (0, -44, "#7C6BFF"), (-58, -32, "#2FD3B8"), (58, -32, "#2FD3B8"))))
        cape = fo("M-80 320 C-190 380 -230 520 -240 650 H240 C230 520 190 380 80 320Z", "#B3202F") + fo("M-240 620 H240 V656 H-240Z", "#fff") + "".join(ov(-210 + i * 60, 638, 6, 10, "#2B2236") for i in range(8))
        return "", manneken(chapeau=couronne, dos=cape, devant=fo("M-92 316 Q0 372 92 316 L108 346 Q0 412 -108 346Z", "#fff") + "".join(ov(x, y, 5, 8, "#2B2236") for x, y in ((-70, 344), (-36, 362), (0, 370), (36, 362), (70, 344))))

    @scene("Belgique", "Pixelle et Manneken-Pix")
    def _():
        para = tr("M0 40 V-420", "#5B4636", 11) + "".join(fo(f"M{a} -330 Q{(a + b) / 2} -362 {b} -330 Q{b * .62} -460 0 -486 Q{a * .62} -460 {a} -330Z", c) for a, b, c in ((-210, -126, "#FF6FAE"), (-126, -42, "#fff"), (-42, 42, "#FF6FAE"), (42, 126, "#fff"), (126, 210, "#FF6FAE"))) + bo(-4, -506, 8, 24, "#5B4636")
        return "", manneken(plus=pantin(560, 1060, 470, g=dict(main="ouverte"), d=dict(angle=100, objet=ici(0, 0, para, 1, -10)), rire=True, cle="q", qui="pixelle", noeud=False))

    def maisons(sol=800, nuit=False):
        r, s = random.Random(5), ""
        for i in range(9):
            x, h, c = i * 216 - 10, r.randint(430, 560), (("#3A3F6E", "#454A80", "#2F3560") if nuit else ("#D9A066", "#C4573A", "#E8C992", "#A8604E", "#CFA77A"))[i % (3 if nuit else 5)]
            y = sol - h
            s += bo(x, y, 208, h, c) + "".join(bo(x + 26 * k, y - 44 * k, 208 - 52 * k, 46, c) for k in range(1, 4)) + ov(x + 104, y - 146, 16, 16, "#FFD98A") + "".join(bo(x + 22 + a * 60, y + 24 + b * 108, 44, 78, "#FFE3A0" if nuit or r.random() < .3 else "#5E7A94", 6) + bo(x + 18 + a * 60, y + 104 + b * 108, 52, 8, "#F6EBD6") for a in range(3) for b in range(3)) + bo(x + 78, sol - 100, 52, 100, "#5C3A26", 8) + bo(x + 60, y - 60, 88, 14, "#F6EBD6", 0, .8)
        return s

    @scene("Belgique", "Grand-Place")
    def _():
        fleurs = seme(420, 6, lambda x, y, r: ov(x, y, 15, 9, ("#FF6F91", "#FFC629", "#fff", "#B14BFF", "#FF8A3D")[int(abs(x - 960) / 130 + abs(y - 960) / 40) % 5]), y=(870, 1070))
        return (degrade("c", (0, "#7CC4F0"), (1, "#FFF0D2")), plein("url(#c)") + nuage(420, 130, 1) + nuage(1560, 110, 1.1) + maisons() + bo(0, 800, 1920, 280, "#B9AC98") + fleurs
                + pantin(1130, 1040, 500, g=dict(main="ouverte"), d=dict(angle=-14), rire=True) + pantin(1510, 1040, 500, g=dict(angle=-14), d=dict(main="ouverte"), cle="q", qui="pixelle"))

    CORNET = "".join(bo(-46 + i * 15, -118 + (i * 37 % 34), 13, 110, ("#FFD45E", "#F5BE3C")[i % 2], 3) for i in range(7)) + fo("M-58 -28 H58 L14 96 H-14Z", "#fff") + fo("M-58 -28 H-20 L-6 96 H-14Z", "#1E1E26") + fo("M-20 -28 H20 L6 96 H-6Z", "#FFD21F") + fo("M20 -28 H58 L14 96 H6Z", "#E2314F") + fo("M-34 -112 Q-10 -150 16 -128 Q44 -132 40 -98 Q10 -84 -34 -112Z", "#FFF6DC")
    @scene("Belgique", "Friterie")
    def _():
        baraque = bo(150, 380, 860, 520, "#F7F1E3", 18) + "".join(bo(150 + i * 86, 330, 86, 90, ("#E2314F", "#fff")[i % 2]) + ov(193 + i * 86, 420, 43, 24, ("#E2314F", "#fff")[i % 2]) for i in range(10)) + bo(240, 480, 560, 230, "#3A2A2A", 8) + bo(220, 700, 600, 30, "#C98B55", 6) + bo(840, 480, 120, 420, "#2FA38F", 8) + "".join(bo(280 + i * 90, 560, 60, 140, c, 10) + bo(296 + i * 90, 536, 28, 28, "#fff", 6) for i, c in enumerate(("#E2314F", "#FFD21F", "#fff", "#8E5B3A", "#5BB98B"))) + bo(330, 200, 500, 110, "#1E1E26", 20) + texte(580, 278, "FRITERIE", 82, "#FFD21F", espace=8) + ov(250, 900, 46, 46, "#2B333D") + ov(920, 900, 46, 46, "#2B333D")
        return (degrade("c", (0, "#4B6CB7"), (.7, "#FFC58A"), (1, "#FFE0B0")), plein("url(#c)") + nuage(1300, 180, 1.1, .8, "#FFE3CC") + crete(860, 30, 5, "#8FB573", rude=.3) + bo(0, 900, 1920, 180, "#8D8577") + baraque + lampions(120, 60, 4, ("#FFE08A", "#FF8A5C", "#8FF0D8"))
                + pantin(1400, 1040, 660, g=dict(main="ouverte"), d=dict(angle=72, objet=ici(4, -30, CORNET, 1.15)), rire=True, tete=3))

    @scene("Belgique", "Gaufres")
    def _():
        def gaufre(x, y, e, a=0): return ici(x, y, bo(-120, -76, 240, 152, "#D98E3A", 22) + "".join(bo(-104 + i * 43, -62 + j * 43, 34, 34, "#B56F24", 6) for i in range(5) for j in range(3)) + seme(16, 4, lambda u, v, r: bo((u - 960) / 9, (v - 540) / 8.4, 10, 10, "#fff", 2, .9)) + fo("M-90 -76 Q-60 -128 -10 -108 Q30 -150 70 -104 Q110 -100 96 -70 Q0 -40 -90 -76Z", "#FFF9EF") + ov(6, -116, 24, 22, "#E2314F") + tr("M6 -136 l8 -12", "#4FA85F", 6), e, a)
        return (biais("c", (0, "#FFD9A0"), (1, "#FF9E80")), plein("url(#c)") + "".join(ov(960, 540, r_, r_, "#fff", .07) for r_ in (300, 520, 760, 1000)) + gaufre(300, 330, 1, -14) + gaufre(720, 250, .8, 12) + gaufre(480, 720, 1.25, 8) + gaufre(900, 680, .85, -18) + gaufre(140, 900, .8, 20)
                + pantin(1400, 1036, 680, g=dict(main="ouverte"), d=dict(angle=62, objet=ici(66, -30, gaufre(0, 0, .72))), rire=True, qui="pixelle", devant=cote("#fff", "#E2314F")))

    @scene("Belgique", "Chocolaterie")
    def _():
        def praline(x, y, k, c): return ici(x, y, (ov(0, 0, 46, 36, c) if k == 0 else bo(-42, -34, 84, 68, c, 14) if k == 1 else coeur(0, 4, 1.05, c)) + tr("M-24 -8 q12 -14 24 0 t24 0", "#FFF1D6", 6))
        etagere = "".join(bo(120, 300 + j * 190, 860, 20, "#A8683A", 6) + "".join(praline(190 + i * 120, 254 + j * 190, (i + j) % 3, ("#5A2D1A", "#7A4326", "#F6E3C4", "#3B1B10")[(i * 3 + j) % 4]).replace("#FFF1D6", "#E9B98A") for i in range(7)) for j in range(4))
        toque = fo("M-100 78 L-106 10 C-170 -14 -148 -96 -84 -84 C-62 -136 62 -136 84 -84 C148 -96 170 -14 106 10 L100 78 Q0 44 -100 78Z", "#fff") + fo("M-102 80 L-104 46 Q0 12 104 46 L102 80 Q0 46 -102 80Z", "#7A4326")
        plateau = bo(-110, -18, 240, 18, "#E9C46A", 8) + "".join(ici(-70 + i * 54, -46, praline(0, 0, i % 3, c), .62) for i, c in enumerate(("#5A2D1A", "#F6E3C4", "#7A4326", "#3B1B10")))
        return (degrade("c", (0, "#F9E3C6"), (1, "#E9BE94")), plein("url(#c)") + "".join(bo(x, 0, 8, 1080, "#EFD0AA") for x in range(0, 1920, 96)) + etagere + bo(330, 60, 440, 110, "#3B1B10", 16) + texte(550, 138, "Chocolats", 80, "#FFE3B5") + bo(0, 960, 1920, 120, "#8A5530")
                + pantin(1400, 1040, 660, g=dict(main="ouverte"), d=dict(angle=62, objet=ici(40, 0, plateau)), rire=True, chapeau=toque, habits=bo(-120, 418, 240, 100, "#7A4326") + fo("M-62 330 h22 l6 92 h-28Z M62 330 h-22 l-6 92 h28Z", "#7A4326")))

    @scene("Belgique", "Mer du Nord")
    def _():
        cabine = lambda x, c: bo(x, 620, 130, 200, "#fff") + "".join(bo(x + i * 44, 620, 22, 200, c) for i in range(3)) + fo(f"M{x - 14} 624 L{x + 65} 540 L{x + 144} 624Z", c) + bo(x + 42, 700, 46, 120, "#5C3A26", 4)
        tram = bo(980, 560, 860, 190, "#F5F1E6", 30) + bo(980, 680, 860, 70, "#E9B52F", 20) + "".join(bo(1010 + i * 118, 590, 92, 76, "#7FB4D6", 8) for i in range(7)) + "".join(ov(x, 756, 22, 22, "#2B333D") for x in (1060, 1160, 1660, 1760)) + tr("M1400 560 L1440 500 L1400 450 M900 448 H1920", "#5A6672", 6)
        cerf = ici(480, 260, fo("M0 -90 L70 0 L0 100 L-70 0Z", "#E2314F") + fo("M0 -90 L70 0 H-70Z", "#FFD21F") + tr("M0 100 q30 60 -10 120 t10 110", "#1E1E26", 5) + "".join(fo(f"M{x} {y} l-22 -12 v24Z M{x} {y} l22 -12 v24Z", "#1E1E26") for x, y in ((8, 170), (0, 260))), 1, 18)
        return (degrade("c", (0, "#8FBAD9"), (1, "#E8EEF0")) + degrade("m", (0, "#5F94A8"), (1, "#8FBCC4")), plein("url(#c)") + nuage(900, 190, 1.4, .8) + nuage(1500, 240, 1.6, .8) + nuage(140, 170, 1.1, .8) + bo(0, 470, 1920, 300, "url(#m)") + tr("M40 530 q30 -14 60 0 t60 0 M300 580 q30 -14 60 0 t60 0 M560 520 q30 -14 60 0 t60 0", "#fff", 6, .7) + bo(880, 740, 1040, 20, "#9A9488") + tram + fo("M-20 660 Q500 620 960 740 T1940 780 V1100 H-20Z", "#EBD3A2") + cabine(90, "#3C86C4") + cabine(270, "#E2574C") + cabine(450, "#3FA37C") + cerf
                + seme(26, 9, lambda x, y, r: ov(x, y, r.uniform(5, 12), 5, "#D9BB84"), y=(900, 1060)) + pantin(1340, 1040, 580, g=dict(main="ouverte", angle=14), d=dict(angle=-14), rire=True, habits=bo(-120, 300, 240, 230, "#F2C230") + tr("M0 320 V500", "#C99412", 6), devant=fo("M-80 318 Q0 362 80 318 L88 344 Q0 388 -88 344Z", "#D9A41C")))

    @scene("Belgique", "Mineur du Borinage")
    def _():
        r = random.Random(6)
        roche = "".join(fo(f"M{x} {y} l{r.randint(60, 120)} {r.randint(-30, 20)} l{r.randint(20, 60)} {r.randint(50, 90)} l{-r.randint(80, 150)} {r.randint(10, 40)}Z", r.choice(("#2C2833", "#37313F", "#231F2A")), .9) for x in range(-60, 1920, 130) for y in range(-20, 1080, 110))
        bois = "".join(bo(x, 120, 46, 860, "#7A4F2E", 6) + bo(x + 8, 120, 8, 860, "#96683F") for x in (130, 860, 1730)) + bo(60, 90, 1800, 54, "#8A5B35", 8)
        wagon = fo("M330 700 H760 L720 880 H370Z", "#6B7280") + bo(320, 684, 450, 28, "#8A93A3", 8) + "".join(ov(360 + i * 50, 676 - (i % 3) * 16, 44, 36, ("#17151C", "#25222C")[i % 2]) for i in range(8)) + "".join(ov(x, 900, 36, 36, "#3B4150") + ov(x, 900, 12, 12, "#A7B0C0") for x in (430, 660)) + tr("M0 944 H1920 M0 990 H1920", "#8A93A3", 10) + "".join(bo(x, 940, 26, 60, "#5C3A26") for x in range(20, 1920, 110))
        pic = bo(-9, -170, 18, 260, "#B07A45", 8) + fo("M-110 -150 Q0 -208 110 -150 Q0 -176 -110 -150Z", "#AEB8C4") + bo(-18, -188, 36, 38, "#7E8896", 6)
        casque = fo("M-140 104 C-140 -14 140 -14 140 104 Q0 66 -140 104Z", "#C9A24A") + fo("M-154 114 Q0 62 154 114 Q156 126 144 128 Q0 84 -144 128 Q-156 126 -154 114Z", "#A9842F") + ov(0, 44, 32, 32, "#4B4B55") + ov(0, 44, 23, 23, "#FFF6C8")
        foulard = fo("M-72 316 Q0 356 72 316 L80 336 Q0 392 -80 336Z", "#C4373F") + fo("M-16 366 L0 420 L22 362Z", "#C4373F") + "".join(ov(x, y, 4, 4, "#fff") for x, y in ((-50, 338), (-24, 350), (4, 354), (32, 348), (56, 336), (2, 386)))
        return (degrade("l", (0, "#FFDFA0AA"), (1, "#FFDFA000"), rad=(1340, 520, 780)), plein("#1C1922") + roche + bois + wagon + "".join(ov(x, 230, 90, 90, "#FFC46B", .3) + bo(x - 18, 200, 36, 54, "#FFE3A0", 8) + tr(f"M{x} 140 V200", "#444", 5) for x in (480, 1100)) + plein("url(#l)")
                + pantin(1340, 1046, 640, g=dict(main="ouverte"), d=dict(angle=98, objet=ici(0, 0, pic, 1, 10)), chapeau=casque, devant=foulard, habits=bo(-120, 430, 240, 100, "#3E5C86") + fo("M-70 320 h24 l2 114 h-24Z M70 320 h-24 l-2 114 h24Z", "#3E5C86")))

    # --- À deux

    def duo(a=None, b=None, x=(1130, 1550), y=1036, h=560):
        return pantin(x[0], y, h, **{**dict(g=dict(main="ouverte"), d=dict(angle=-14), rire=True), **(a or {})}) + pantin(x[1], y, h, cle="q", qui="pixelle", **{**dict(g=dict(angle=-14), d=dict(main="ouverte")), **(b or {})})

    @scene("Pix et Pixelle", "Feu de camp")
    def _():
        tente = fo("M120 900 L400 500 L680 900Z", "#F2884B") + fo("M400 500 L680 900 L780 880 L470 510Z", "#C4602C") + fo("M330 900 L400 640 L470 900Z", "#5A2A1E")
        feu = "".join(ici(1340, 1010, bo(-90, -14, 180, 28, "#7A4A2C", 14), 1, a) for a in (-14, 14)) + fo("M1270 1000 Q1250 900 1320 850 Q1316 900 1346 820 Q1420 890 1410 1000Z", "#FF8A2B") + fo("M1300 1000 Q1300 930 1340 890 Q1386 940 1376 1000Z", "#FFD84A")
        baton = lambda c: tr("M0 30 L-10 -110", "#8A5530", 8) + bo(-26, -150, 32, 42, c, 12)
        return (degrade("c", (0, "#0B1537"), (1, "#2F4A7E")) + degrade("l", (0, "#FFB04Acc"), (1, "#FFB04A00"), rad=(1340, 920, 620)), plein("url(#c)") + etoiles(260, 12, 640) + ov(320, 220, 66, 66, "#FFF2C8") + foret(34, 880, 330, "#122B3E", 5) + foret(20, 930, 220, "#0D2030", 9, (100, 1840)) + bo(0, 900, 1920, 180, "#1E3A34") + tente + plein("url(#l)")
                + duo(dict(g=dict(main="ouverte"), d=dict(angle=70, objet=ici(0, 0, baton("#fff"), 1, 30))), dict(g=dict(angle=70, objet=ici(0, 0, baton("#FFD3E6"), 1, 30)), d=dict(main="ouverte"), rire=True), (1060, 1620)) + feu)

    @scene("Pix et Pixelle", "Cinéma")
    def _():
        def pop(e): return ici(0, 0, "".join(ov(-40 + i * 16, -62 - (i * 29 % 26), 18, 17, ("#FFF3C8", "#FFE08A")[i % 2]) for i in range(6)) + fo("M-56 -54 H56 L40 70 H-40Z", "#fff") + "".join(fo(f"M{-56 + i * 45} -54 h22 l{-i * 7 + 4} 124 h-16Z", "#E2314F") for i in range(3)), e)
        sieges = "".join(bo(x, 930, 190, 220, "#7A1730", 50) + bo(x + 20, 950, 150, 60, "#96213F", 26) for x in range(-40, 1920, 214))
        lun = "".join(bo(-126 + i * 134, 158, 118, 88, c, 18, .8) for i, c in enumerate(("#E2314F", "#2F7FE0"))) + tr("M-126 158 H-8 M8 158 H126 M-10 190 H10", "#fff", 10)
        return (degrade("c", (0, "#1A0D22"), (1, "#3A1430")) + degrade("l", (0, "#BFE9FF66"), (1, "#BFE9FF00"), rad=(620, 380, 900)), plein("url(#c)") + bo(110, 90, 900, 520, "#0E1B30", 12) + ici(130, 110, '<svg width="860" height="480" viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMid slice">' + plein("#5B3FA8") + etoiles(80, 3, 600) + ov(960, 640, 300, 300, "#FFB36B") + crete(820, 80, 4, "#2A1B5C", rude=.3) + texte(960, 460, "PIXEL OS", 240, "#fff", espace=10) + texte(960, 600, "LE FILM", 110, "#FFE14D", espace=22) + '</svg>') + plein("url(#l)") + "".join(bo(x, 0, 90, 1080, "#5E1230", 0, .9) for x in (0, 1830))
                + duo(dict(d=dict(angle=36, objet=ici(0, -30, pop(.95))), chapeau=lun), dict(chapeau=lun, rire=True), y=1000) + sieges)

    @scene("Pix et Pixelle", "Platines")
    def _():
        table = bo(780, 800, 1100, 240, "#171029", 20) + neon(tr("M800 804 H1860", "#22E6FF", 6)) + "".join(ov(x, 800, 130, 30, "#0A0716") + ov(x, 796, 112, 24, "#2A2140") + ov(x, 796, 34, 8, c) for x, c in ((960, TURQ), (1700, ROSE))) + bo(1180, 780, 300, 36, "#2A2140", 8) + "".join(bo(1200 + i * 34, 770, 20, 20, c, 4) for i, c in enumerate(("#FF4FA3", "#FFE14D", "#2FD3B8", "#22E6FF") * 2)) + texte(1330, 950, "PIX &amp; PIXELLE", 92, "#fff", espace=8)
        casque = tr("M-168 190 C-190 -10 190 -10 168 190", "#22283F", 24) + bo(-216, 140, 62, 120, "#22283F", 26) + bo(154, 140, 62, 120, "#22283F", 26) + bo(-206, 170, 12, 60, "#FFE14D", 6) + bo(194, 170, 12, 60, "#FFE14D", 6)
        eq = "".join(bo(40 + i * 46, 900 - h, 34, h, f"hsl({170 + i * 8} 85% 62%)", 5, .85) for i, h in enumerate([90 + 260 * abs(math.sin(i * .7)) + 90 * abs(math.sin(i * 1.9)) for i in range(16)]))
        return (degrade("c", (0, "#1A0838"), (1, "#5A1478")), plein("url(#c)") + "".join(fo(f"M{x} 0 L{x + a} 1080 h{b} L{x + 20} 0Z", c, .2) for x, a, b, c in ((300, -300, 260, "#22E6FF"), (760, 40, 260, "#FF4FA3"), (1180, -100, 300, "#FFE14D"), (1600, 60, 260, "#22E6FF"))) + eq + confettis(60, 6)
                + duo(dict(chapeau=casque, d=dict(angle=-30)), dict(chapeau=casque, noeud=False, g=dict(angle=-30), rire=True), (1120, 1540), 1010, 580) + table)

    @scene("Pix et Pixelle", "Partie de console")
    def _():
        manette = lambda c: fo("M-70 -30 Q-96 40 -66 54 Q-40 56 -30 24 H30 Q40 56 66 54 Q96 40 70 -30 Q0 -48 -70 -30Z", c) + tr("M-52 -8 h24 M-40 -20 v24", "#fff", 8) + "".join(ov(x, y, 6, 6, k) for x, y, k in ((34, -14, "#FFE14D"), (50, -4, "#2FD3B8"), (34, 6, "#FF4FA3")))
        jeu = '<svg x="150" y="230" width="780" height="440" viewBox="0 0 780 440">' + bo(0, 0, 780, 440, "#6CC5F2") + "".join(bo(x, y, 40, 40, c, 4) for x, y, c in [(i * 40, 400, "#5BAA4A") for i in range(20)] + [(i * 40, 360, "#7CCB62") for i in range(20)] + [(200 + i * 40, 240, "#D98E3A") for i in range(3)] + [(480 + i * 40, 180, "#D98E3A") for i in range(4)]) + "".join(ov(220 + i * 40, 210, 12, 14, "#FFD23F") for i in range(3)) + logo(120, 320, 74, NUIT, TURQ) + "".join(bo(x, 40, 90, 24, "#fff", 10, .8) for x in (80, 400, 620)) + texte(700, 40, "x 50", 34, "#fff") + '</svg>'
        return (degrade("c", (0, "#2A2352"), (1, "#4B3A86")) + degrade("l", (0, "#8FD8FF55"), (1, "#8FD8FF00"), rad=(540, 450, 800)), plein("url(#c)") + "".join(bo(x, y, 90, 90, c, 14, .35) for x, y, c in ((1080, 120, TURQ), (1190, 190, ROSE), (1700, 130, "#FFE14D"), (1580, 220, "#7C9BFF"))) + bo(130, 210, 820, 480, "#120E26", 24) + jeu + bo(100, 760, 880, 40, "#8A5530", 8) + bo(140, 800, 800, 160, "#6E4124", 8) + bo(470, 700, 140, 62, "#2B333D", 10) + bo(0, 960, 1920, 120, "#33285E") + ov(1340, 1020, 480, 50, "#7C6BFF", .6) + plein("url(#l)")
                + duo(dict(g=dict(angle=-52), d=dict(angle=-52), devant=ici(0, 470, manette(NUIT))), dict(g=dict(angle=-52), d=dict(angle=-52), devant=ici(0, 470, manette("#8E7BFF")))))

    @scene("Pix et Pixelle", "Halloween")
    def _():
        def citrouille(x, y, e): return ici(x, y, ov(-44, 0, 44, 58, "#E8731C") + ov(44, 0, 44, 58, "#E8731C") + ov(0, 0, 48, 62, "#FF8A2B") + bo(-9, -84, 18, 30, "#4C7A34", 6) + fo("M-44 -10 L-28 -34 L-12 -10Z M44 -10 L28 -34 L12 -10Z M-52 12 Q0 56 52 12 L30 22 L20 12 L4 28 L-12 12 L-26 24Z", "#FFE36E"), e)
        sorcier = ov(0, 84, 200, 28, "#2B1B4A") + fo("M-98 82 Q-50 -40 -10 -150 Q30 -168 60 -130 Q30 -130 36 -110 Q60 0 98 82 Q0 108 -98 82Z", "#3B2766") + fo("M-92 60 Q0 88 90 60 L98 82 Q0 108 -98 82Z", "#FF8A2B")
        chauve = "".join(ici(x, y, fo("M0 0 Q-20 -34 -70 -26 Q-54 -10 -56 14 Q-34 -2 -22 16 Q-10 6 0 22 Q10 6 22 16 Q34 -2 56 14 Q54 -10 70 -26 Q20 -34 0 0Z", "#140B26"), e) for x, y, e in ((520, 200, 1), (760, 320, .7), (980, 180, .8), (1720, 210, .9)))
        return (degrade("c", (0, "#1A0F3C"), (.7, "#6B2A6E"), (1, "#F2803A")), plein("url(#c)") + ov(620, 400, 200, 200, "#FFE9A8") + chauve + crete(840, 40, 8, "#24133F", rude=.5) + tr("M180 900 C200 700 120 620 190 440 M184 640 L90 540 M186 580 L300 470 M160 520 L110 420", "#120820", 26) + crete(930, 20, 4, "#150A28", rude=.3) + citrouille(420, 960, 1.2) + citrouille(620, 990, .9) + citrouille(860, 970, 1) + citrouille(1810, 990, 1.1)
                + duo(dict(chapeau=sorcier), dict(chapeau=sorcier, noeud=False, rire=True, devant=cote("#FF8A2B", "#3B2766"))))

    @scene("Pix et Pixelle", "Anniversaire")
    def _():
        gateau = bo(300, 700, 420, 190, "#FFD9A8", 20) + bo(300, 700, 420, 70, "#fff", 20) + "".join(ov(322 + i * 42, 770, 20, 28, "#fff") for i in range(10)) + bo(370, 560, 280, 144, "#FFB0D2", 18) + bo(370, 560, 280, 50, TURQ, 18) + "".join(ov(390 + i * 40, 610, 18, 24, TURQ) for i in range(7)) + "".join(bo(x, 480, 13, 82, c, 6) + fo(f"M{x + 6} 440 q16 22 0 36 q-16 -14 0 -36Z", "#FFB23F") for x, c in ((420, "#7C6BFF"), (504, "#FF4FA3"), (588, "#FFC629"))) + bo(200, 886, 620, 26, "#E3EAF3", 13) + bo(480, 912, 60, 150, "#C9D3DF")
        return (biais("c", (0, "#FFF1C9"), (1, "#FFC9DE")), plein("url(#c)") + "".join(fo(f"M{i * 128} {70 + 30 * math.sin(i):.0f} h112 l-56 100Z", c) for i, c in enumerate(("#FF6F91", "#FFC629", "#2FD3B8", "#7C6BFF", "#FF9F55") * 3)) + confettis(110, 14) + "".join(ballon(x, y, c, e) for x, y, c, e in ((170, 430, "#FF6F91", 1.1), (890, 380, "#7C6BFF", 1), (1330, 330, "#FFC629", 1.1), (1780, 400, "#2FD3B8", 1.1))) + gateau
                + duo(dict(chapeau=chapeau_fete("#7C6BFF", "#FFC629"), d=dict(main="ouverte", angle=-20)), dict(chapeau=chapeau_fete("#2FD3B8", "#fff"), noeud=False, rire=True, g=dict(main="ouverte", angle=-20))))

    @scene("Pix et Pixelle", "Nouvel An")
    def _():
        def feu(x, y, r_, c, n=22): return neon("".join(tr(f"M{x + r_ * .3 * math.cos(a):.0f} {y + r_ * .3 * math.sin(a):.0f} L{x + r_ * math.cos(a):.0f} {y + r_ * math.sin(a):.0f}", c, 5) + ov(x + r_ * 1.1 * math.cos(a), y + r_ * 1.1 * math.sin(a), 5, 5, "#fff") for a in (k * 2 * math.pi / n for k in range(n))))
        return (degrade("c", (0, "#080B26"), (1, "#2B2A6B")), plein("url(#c)") + etoiles(150, 10, 700) + feu(360, 300, 200, "#FFC629") + feu(820, 220, 150, "#FF4FA3") + feu(620, 520, 120, "#2FD3B8", 18) + feu(1340, 220, 170, "#8FD0FF") + feu(1720, 340, 160, "#FF8A3D") + maisons(960, True) + bo(0, 960, 1920, 120, "#1A1B45") + confettis(80, 20)
                + duo(dict(chapeau=chapeau_fete("#FFC629", "#fff"), d=dict(main="ouverte", angle=-14)), dict(chapeau=chapeau_fete("#FF4FA3", "#FFC629"), noeud=False, rire=True, g=dict(main="ouverte", angle=-14), devant=cote("#FFC629", "#FF8A3D"))))

    @scene("Pix et Pixelle", "Saint-Valentin")
    def _():
        banc = bo(850, 800, 980, 36, "#A8683A", 12) + bo(850, 850, 980, 30, "#8A5530", 12) + "".join(bo(x, 880, 34, 150, "#4B3A4E", 6) for x in (900, 1746))
        return (degrade("c", (0, "#5A3F9E"), (.6, "#FF8FB0"), (1, "#FFD3A8")), plein("url(#c)") + ov(620, 620, 230, 230, "#FFE9B8") + nuage(300, 260, 1.2, .5, "#FFD9E8") + nuage(1650, 200, 1.1, .5, "#FFD9E8") + crete(850, 46, 4, "#8E4F8C", rude=.3) + crete(950, 26, 9, "#5C356E", rude=.3) + seme(26, 8, lambda x, y, r: coeur(round(x), round(y), round(r.uniform(.4, 1.2), 2), r.choice(("#fff", "#FF4F7B", "#FFD0E0")), .8, round(r.uniform(-20, 20))), (700, 1900), (80, 420)) + banc
                + duo(dict(d=dict(angle=84, objet=ici(0, -40, coeur(0, 0, 1.7, "#FF2E5C"))), g=dict(angle=-10)), dict(g=dict(angle=-56), d=dict(angle=-56), rire=True, tete=-5)))

    @scene("Pix et Pixelle", "Dans l'espace")
    def _():
        casque = '<ellipse cx="0" cy="180" rx="226" ry="186" fill="#BFEFFF" opacity=".16"/><ellipse cx="0" cy="180" rx="226" ry="186" fill="none" stroke="#fff" stroke-width="10" opacity=".9"/>' + tr("M-160 90 Q-120 30 -50 14", "#fff", 14, .7)
        fusee = ici(420, 520, fo("M0 -300 C120 -190 110 40 80 170 H-80 C-110 40 -120 -190 0 -300Z", "#F4F7FA") + fo("M0 -300 C60 -246 84 -170 88 -110 H-88 C-84 -170 -60 -246 0 -300Z", "#FF6F91") + ov(0, -20, 46, 46, TURQ) + ov(0, -20, 32, 32, "#12355A") + fo("M-86 40 L-170 190 L-76 160Z M86 40 L170 190 L76 160Z", "#FF6F91") + fo("M-50 176 Q0 360 50 176Z", "#FFB23F") + fo("M-26 176 Q0 280 26 176Z", "#FFF1A8"), 1, 24)
        return (degrade("c", (0, "#0A0F33"), (1, "#3B2478")) + degrade("n", (0, "#FF4FA366"), (1, "#FF4FA300"), rad=(1500, 260, 700)) + degrade("m", (0, "#2FD3B855"), (1, "#2FD3B800"), rad=(300, 860, 700)), plein("url(#c)") + plein("url(#n)") + plein("url(#m)") + etoiles(320, 31) + ov(980, 230, 96, 96, "#FFB36B") + '<ellipse cx="980" cy="230" rx="170" ry="34" fill="none" stroke="#FFE3B0" stroke-width="12" transform="rotate(-16 980 230)"/>' + fusee
                + pantin(1130, 860, 500, g=dict(main="ouverte"), d=dict(main="ouverte", angle=-30), rire=True, tour=-12, jambes=(12, 20), ombre=0, chapeau=casque) + pantin(1580, 900, 500, g=dict(main="ouverte", angle=-30), d=dict(main="ouverte"), tour=11, jambes=(20, 10), ombre=0, cle="q", qui="pixelle", chapeau=casque))

    # --- Boussu : les vrais bâtiments, schématisés

    def arc(x, y, l, h): return f"M{x - l / 2} {y} V{y - h + l / 2} A{l / 2} {l / 2} 0 0 1 {x + l / 2} {y - h + l / 2} V{y}Z"
    def baie(x, y, l, h, vitre, pierre="#EFE6D6", bois="#F7F3EA"):
        return fo(arc(x, y, l + 22, h + 12), pierre) + fo(arc(x, y, l, h), vitre) + tr(f"M{x} {y} V{y - h} M{x - l / 2} {y - h + l / 2} H{x + l / 2}", bois, 4) + fo(f"M{x - l * .4} {y - h * .1} L{x + l * .1} {y - h * .62} h{l * .16} L{x - l * .2} {y - h * .1}Z", "#fff", .22) + bo(x - 11, y - h - 20, 22, 24, pierre, 3) + bo(x - l / 2 - 16, y - 2, l + 32, 10, pierre, 3)
    def briques(x, y, w, h, c="#B4533A", clair="#C9694C", sombre="#9A4230", graine=1):
        r = random.Random(graine)
        return bo(x, y, w, h, c) + "".join(bo(round(r.uniform(x, x + w - 26)), y + 8 + 14 * r.randrange(max(1, int((h - 16) // 14))), 24, 9, r.choice((clair, sombre)), 2, .7) for _ in range(int(w * h / 1900)))
    def feuillage(x, y, e, teintes, graine=1):
        r = random.Random(graine)
        return ici(x, y, bo(-12, -120, 24, 130, "#6B4630", 8) + "".join(ov(r.gauss(0, 58), -205 + r.gauss(0, 48), r.uniform(38, 70), r.uniform(34, 60), t) for t in teintes for _ in range(7)) + "".join(ov(r.gauss(-22, 50), -235 + r.gauss(0, 38), 9, 6, "#fff", .22) for _ in range(20)), e)
    def cadran(x, y, r): return ov(x, y, r * 1.28, r * 1.28, "#D9CDB8") + ov(x, y, r, r, "#FFFDF4") + "".join(tr(f"M{x + r * .74 * math.sin(a):.1f} {y - r * .74 * math.cos(a):.1f} L{x + r * .88 * math.sin(a):.1f} {y - r * .88 * math.cos(a):.1f}", "#2B333D", 3) for a in (k * math.pi / 6 for k in range(12))) + tr(f"M{x} {y} L{x - r * .4} {y - r * .28} M{x} {y} L{x + r * .3} {y - r * .6}", "#2B333D", 5) + ov(x, y, 4, 4, "#2B333D")
    LUMIERE = degrade("lum", (0, "#FFF3D058"), (1, "#FFF3D000"), rad=(360, 120, 1300)) + degrade("bas", (0, "#1A234000"), (1, "#1A234055"))
    ECLAT = plein("url(#lum)") + '<rect y="700" width="1920" height="380" fill="url(#bas)"/>'
    def trio(a, b, c, x=(1030, 1320, 1690), y=1050): return pantin(x[0], y, 400, cle="t1", **a) + pantin(x[1], y, 400, cle="t2", **b) + pantin(x[2], y + 4, 460, cle="t3", **c)
    PIX_, PIXELLE_ = dict(g=dict(main="ouverte"), d=dict(angle=-12), rire=True), dict(qui="pixelle", g=dict(main="ouverte"), d=dict(angle=-12), rire=True)
    PERE = grospix(g=dict(main="ouverte", angle=-10), d=dict(angle=6, objet=CANNE))

    def decapotable(x, y, e):
        roue = lambda a: ov(a, 0, 62, 62, "#23262D") + ov(a, 0, 40, 40, "#F4F6F8") + ov(a, 0, 26, 26, "#FF7DB8") + ov(a, 0, 9, 9, "#fff")
        caisse = fo("M-352 -36 C-372 -110 -330 -152 -250 -158 L-196 -160 L-180 -146 H104 L128 -166 C220 -166 330 -142 356 -96 C372 -64 362 -20 344 -8 H-336 Q-350 -14 -352 -36Z", "url(#rose)")
        return ici(x, y, ov(0, 58, 380, 20, "#101626", .4) + bo(-190, -214, 70, 90, "#FFF0F6", 22) + pantin(-70, -14, 330, cle="bm", ombre=0, **BOURGMESTRE) + tr("M96 -150 L150 -262", "#E8EDF2", 13) + fo("M104 -152 L154 -254 L166 -250 L132 -150Z", "#D9F4FF", .7) + caisse
                   + tr("M-330 -62 H346", "#fff", 6, .9) + tr("M-320 -126 Q-260 -146 -196 -146 M140 -152 Q250 -150 324 -106", "#fff", 7, .55) + fo("M-246 -8 A74 74 0 0 1 -98 -8Z M150 -8 A74 74 0 0 1 298 -8Z", "#B3216B") + bo(-10, -104, 52, 9, "#fff", 4) + tr("M-92 -140 V-16 M84 -140 V-16", "#D8307F", 4, .7)
                   + roue(-172) + roue(224) + ov(342, -88, 17, 22, "#FFF6C8") + bo(330, -36, 44, 16, "#E8EDF2", 8) + bo(-372, -36, 44, 16, "#E8EDF2", 8) + ov(-346, -96, 9, 16, "#FF3B3B"), e)

    @scene("Boussu", "Boussu maison communale")
    def _():
        P, H = "#E6DCCB", 706; X = [960 + i * 218 for i in range(-3, 4)]; v, v2 = "url(#v1)", "url(#v2)"
        s = briques(210, 214, 1500, H - 214) + bo(200, 640, 1520, 66, P) + tr("M200 668 H1720", "#C9BCA6", 3)
        s += "".join(bo(a - 109 - 17, 236, 34, 194, P, 3) + bo(a - 109 - 24, 236, 48, 14, "#D3C6B0", 3) + bo(a - 109 - 17, 460, 34, 184, P, 3) + bo(a - 109 - 24, 460, 48, 14, "#D3C6B0", 3) for a in X + [X[-1] + 218])
        s += bo(190, 428, 1540, 34, P, 3) + tr("M190 446 H1730", "#C9BCA6", 3) + "".join(baie(a, 416, 104, 158, v2) for a in X) + "".join(baie(a, 626, 104, 146, v) + bo(a - 56, 618, 112, 14, "#6E8F4A", 6) + "".join(ov(a - 48 + k * 14, 616, 7, 7, ("#F2495C", "#FF8FA8", "#FFB25C")[k % 3]) for k in range(8)) for i, a in enumerate(X) if i != 3)
        s += fo(arc(960, 706, 146, 238), P) + fo(arc(960, 706, 114, 218), "#1D3346") + tr("M960 706 V560 M903 548 H1017", "#5F7C92", 6) + bo(870, 700, 180, 14, "#D3C6B0", 3) + bo(850, 396, 220, 12, P, 3) + "".join(bo(858 + k * 20, 408, 9, 26, P, 2) for k in range(11))
        toits = fo("M400 176 L420 112 H1500 L1520 176Z", "#4E5866") + "".join(fo(f"M{a - 128} 176 L{a - 88} 66 H{a + 88} L{a + 128} 176Z", "#5B6675") + bo(a - 96, 56, 192, 14, P, 4) + bo(a - 34, 100, 68, 66, P, 6) + bo(a - 19, 114, 38, 44, "#2B4257", 4) for a in (324, 1596))
        s = toits + bo(196, 196, 1528, 22, P, 3) + bo(206, 172, 1508, 9, P) + "".join(bo(212 + k * 30, 180, 12, 18, P, 2) for k in range(50)) + "".join(bo(a - 109 - 16, 160, 32, 40, P, 3) for a in X + [X[-1] + 218]) + s
        s += fo("M868 186 V112 Q868 92 890 90 V72 H1030 V90 Q1052 92 1052 112 V186Z", P) + bo(852, 178, 216, 16, "#D3C6B0", 4) + bo(876, 62, 168, 14, "#D3C6B0", 4) + cadran(960, 128, 38) + bo(922, 22, 12, 42, P) + bo(986, 22, 12, 42, P) + fo("M904 24 Q960 -26 1016 24Z", "#4E5866")
        s += "".join(tr("M1010 470 L1100 420", "#6B5A48", 6) + fo(f"M{1100 + k * 26} 420 h26 v62 h-26Z", c) for k, c in enumerate(("#1E1E26", "#FFD21F", "#E2314F")))
        cote = briques(0, 330, 196, 376, "#C98F63", "#D9A478", "#B87E54", 4) + briques(1724, 330, 196, 376, "#D3AE86", "#E3C29C", "#BF9870", 5) + "".join(bo(a, b, 54, 84, "#5D7F9C", 5) + bo(a - 5, b + 84, 64, 8, P) for a in (28, 114, 1752, 1838) for b in (390, 540)) + bo(0, 318, 196, 14, "#5B4A44") + bo(1724, 318, 196, 14, "#5B4A44")
        sol = bo(0, 706, 1920, 60, "#D8CCB9") + tr("M0 766 H1920", "#B7A995", 8) + bo(0, 770, 1920, 310, "#747B88") + "".join(fo(f"M{700 + k * 74} 780 h40 l{-30 + k * 9} 150 h-56Z", "#F6F4EE", .92) for k in range(8))
        return (degrade("c", (0, "#3F97EA"), (.7, "#BFE3FA")) + degrade("v1", (0, "#4B7596"), (1, "#1F3A50")) + degrade("v2", (0, "#D5EEFF"), (1, "#6FA9D2")) + degrade("rose", (0, "#FF86BE"), (.5, "#FF4FA3"), (1, "#D92C82")) + LUMIERE,
                plein("url(#c)") + nuage(560, 90, .9) + nuage(1330, 80, .8) + nuage(100, 210, .9) + cote + s + sol + feuillage(70, 790, 1.35, ("#4C8F3D", "#66A94C", "#8CC562"), 3) + feuillage(1880, 790, 1.4, ("#4C8F3D", "#66A94C", "#8CC562"), 6) + ECLAT + decapotable(440, 985, 1.02) + trio(PIX_, PIXELLE_, PERE))

    @scene("Boussu", "Boussu château")
    def _():
        P, o = "#CFCBC2", "#A9A59C"; ro = random.Random(6)
        bosse = lambda x, y, w, h: bo(x, y, w, h, P) + "".join(bo(x + 4 + i * (w - 8) / 3 + (0 if j % 2 else 5), y + 5 + j * 38, (w - 8) / 3 - 7, 31, ro.choice(("#DAD6CD", "#C2BEB4", "#D3CFC6")), 6) for j in range(int(h // 38)) for i in range(3))
        aile = briques(1010, 270, 640, 520, "#BF6A48", "#D0805C", "#A65539", 2) + bo(1000, 252, 660, 22, P, 3) + "".join(bo(1012 + k * 32, 274, 14, 12, P, 2) for k in range(20)) + bo(1004, 440, 652, 16, P, 3) + "".join(bo(a - (k % 2) * 6, 280 + k * 42, 34 + (k % 2) * 12, 38, "#BDB9B0", 4) for a in (1004, 1616) for k in range(12))
        aile += "".join(bo(a - 66, 292, 132, 148, P, 5) + bo(a - 46, 306, 92, 122, "url(#v)", 2) + tr(f"M{a} 306 V428 M{a - 46} 356 H{a + 46}", P, 11) + fo(f"M{a - 40} 424 L{a + 20} 312 h16 L{a - 14} 424Z", "#fff", .18) for a in (1190, 1460)) + "".join(fo(f"M{a - 84} 742 Q{a} 640 {a + 84} 742Z", P) + fo(f"M{a - 46} 740 Q{a} 676 {a + 46} 740Z", "#2A211D") for a in (1190, 1460))
        tour = briques(300, 300, 150, 490, "#BF6A48", "#D0805C", "#A65539", 7) + "".join(bo(296 + (k % 2) * 8, 300 + k * 28, 10, 14, "#A65539", 2) for k in range(17)) + briques(170, 600, 250, 190, "#B9603F", "#CC7B58", "#9F5036", 8)
        def jambe(x): return bosse(x, 296, 176, 494) + bo(x - 8, 280, 192, 20, P, 4) + bo(x - 4, 462, 184, 14, o, 3) + "".join(fo(f"M{x + 10 + k * 40} 436 l18 -24 l18 24 l-18 22Z", "#E3DFD6") for k in range(4)) + ov(x + 88, 356, 46, 46, o) + ov(x + 88, 356, 32, 32, "#E3DFD6") + ov(x + 88, 356, 18, 18, "#B7B3AA") + fo(arc(x + 88, 706, 96, 196), o) + fo(arc(x + 88, 700, 74, 176), "#8F8B83") + fo(arc(x + 94, 700, 58, 160), "#9F9B92")
        porche = bo(626, 290, 212, 500, P) + bo(630, 282, 204, 212, "#33424F", 4) + "".join(bo(638 + k * 40, 292, 32, 190, "url(#v)", 2) for k in range(5)) + bo(620, 272, 224, 16, "#3A3F45", 3) + "".join(ov(a, 528, 30, 30, o) + ov(a, 528, 18, 18, "#26333F") for a in (690, 774)) + fo(arc(732, 790, 196, 232), o) + "".join(tr(f"M{732 + 84 * math.cos(t):.0f} {656 - 84 * math.sin(t):.0f} L{732 + 100 * math.cos(t):.0f} {656 - 100 * math.sin(t):.0f}", "#86827A", 4) for t in (k * math.pi / 9 for k in range(10))) + fo(arc(732, 790, 156, 212), "url(#v)") + tr("M732 790 V580 M654 664 H810", "#2E3A44", 7)
        A = (("#E08A2E", "#F0B03A", "#C9642A"), ("#E7A23A", "#D9742C", "#F4C85A"), ("#B9A33A", "#E0B040", "#C97A2C"))
        arbres = "".join(feuillage(x, y, e, A[i % 3], i + 3) for i, (x, y, e) in enumerate(((60, 800, 2.1), (250, 790, 1.7), (900, 760, 1.6), (1080, 740, 1.7), (1300, 750, 1.8), (1540, 760, 1.7), (1740, 800, 2.1), (1890, 800, 2))))
        herbe = fo("M-20 780 Q480 748 960 780 T1940 776 V1100 H-20Z", "url(#h)") + fo("M650 786 H816 C860 860 1000 960 1180 1100 H480 C560 980 640 880 650 786Z", "#E6D5AE") + "".join(ov(600 + (k * 53) % 300 + k * 6, 830 + k * 24, 26, 6, "#CDB98C", .8) for k in range(10))
        feuilles = seme(90, 4, lambda x, y, r: ici(round(x), round(y), fo("M0 -14 C14 -8 12 10 0 14 C-12 10 -14 -8 0 -14Z", r.choice(("#E08A2E", "#F0B03A", "#C9642A"))), round(r.uniform(.5, 1), 2), round(r.uniform(0, 360))), y=(820, 1070)) + seme(24, 9, lambda x, y, r: ici(round(x), round(y), fo("M0 -14 C14 -8 12 10 0 14 C-12 10 -14 -8 0 -14Z", r.choice(("#F0B03A", "#E08A2E"))), .8, round(r.uniform(0, 360))), y=(120, 800))
        haies = "".join(ov(a, 792, 46, 26, c) for a, c in ((470, "#6E8F46"), (530, "#7FA04E"), (590, "#6E8F46"), (880, "#7FA04E"), (940, "#6E8F46"), (1004, "#7FA04E")))
        return (degrade("c", (0, "#6FA6E0"), (.75, "#FFE3BE")) + degrade("v", (0, "#6B8FA8"), (1, "#22384A")) + degrade("h", (0, "#A9BC5A"), (1, "#6F8F3E")) + LUMIERE,
                plein("url(#c)") + nuage(480, 150, 1.1, .85, "#FFF6E8") + nuage(1420, 120, 1, .85, "#FFF6E8") + arbres + herbe + tour + aile + porche + jambe(450) + jambe(838) + haies + ECLAT + feuilles + trio(PIX_, {**PIXELLE_, "g": dict(angle=-12), "d": dict(main="ouverte")}, PERE, (1060, 1340, 1700)))

    @scene("Boussu", "Boussu gare")
    def _():
        P = "#EADFCC"; v = "url(#v)"
        def fen(x, y, l=62, h=120): return bo(x - l / 2 - 10, y - h - 10, l + 20, h + 16, P, 6) + bo(x - l / 2, y - h, l, h, v, 4) + tr(f"M{x} {y - h} V{y} M{x - l / 2} {y - h * .64} H{x + l / 2}", "#FFF6E4", 5) + bo(x - l / 2 - 16, y, l + 32, 10, P, 3)
        def pignon(x0, x1, y, h): m = (x0 + x1) / 2; return fo(f"M{x0} {y + 2} L{m} {y - h} L{x1} {y + 2}Z", "#B4533A") + tr(f"M{x0 - 20} {y + 12} L{m} {y - h - 6} L{x1 + 20} {y + 12}", "#4B4657", 20)
        aile = briques(1020, 460, 860, 290, graine=5) + fo("M1000 470 L1050 380 H1900 V470Z", "#565064") + "".join(fen(a, 690, 66, 130) for a in (1120, 1290, 1460, 1630, 1800)) + bo(1010, 520, 910, 20, "#6B4B45", 4) + "".join(fo(f"M{1012 + k * 26} 540 h22 l-11 18Z", P) for k in range(35)) + "".join(bo(a, 540, 14, 212, "#4B4657", 4) + tr(f"M{a - 34} 542 Q{a + 7} 548 {a + 7} 588 Q{a + 7} 548 {a + 48} 542", "#4B4657", 7) for a in (1200, 1375, 1545, 1715, 1888))
        petite = briques(250, 500, 330, 250, graine=6) + pignon(250, 580, 500, 130) + fen(340, 690, 66, 124) + fen(480, 690, 66, 124) + bo(300, 372, 44, 80, "#9A4230") + bo(294, 362, 56, 14, P, 3)
        corps = "".join(bo(a, 118, 46, 110, "#9A4230") + bo(a - 7, 108, 60, 14, P, 3) for a in (610, 944)) + briques(570, 260, 460, 490, graine=7) + pignon(570, 1030, 260, 160) + "".join(bo(a, 262, 28, 488, P, 3) for a in (570, 1002)) + bo(560, 494, 480, 18, P, 3) + bo(560, 722, 480, 30, P, 3) + "".join(fen(a, 452, 62, 126) for a in (670, 800, 930)) + fen(670, 700, 62, 120) + fen(930, 700, 62, 120) + fo(arc(800, 752, 116, 190), P) + fo(arc(800, 752, 90, 172), "#2F6F63") + tr("M800 752 V582 M756 636 H844", "#7FC2B2", 6) + ov(812, 690, 5, 5, "#FFD98A") + cadran(800, 204, 32)
        plaque = bo(670, 514, 260, 54, "#1F4FA3", 8) + tr("M680 524 H920 M680 558 H920", "#fff", 2, .5) + texte(800, 556, "BOUSSU", 44, "#fff", espace=4)
        bus = ici(20, 990, ov(250, 8, 330, 20, "#101626", .4) + bo(-60, -300, 610, 286, "url(#j)", 34) + bo(-60, -262, 560, 112, "#24364A", 16) + "".join(bo(k * 108 - 48, -254, 94, 96, "#8FC4E4", 10) + fo(f"M{k * 108 - 36} -164 L{k * 108 + 10} -248 h18 L{k * 108 - 12} -164Z", "#fff", .3) for k in range(4)) + bo(396, -258, 84, 236, "#24364A", 10) + bo(404, -250, 32, 220, "#8FC4E4", 6) + bo(442, -250, 32, 220, "#8FC4E4", 6) + bo(496, -262, 54, 126, "#8FC4E4", 14) + bo(-60, -112, 440, 20, "#E2314F") + bo(150, -294, 230, 28, "#12151B", 6) + texte(265, -272, "BOUSSU", 24, "#FFB52E", espace=5) + "".join(ov(a, -14, 50, 50, "#23262D") + ov(a, -14, 24, 24, "#DDE3EA") for a in (90, 330)) + ov(542, -74, 12, 18, "#FFF3C4") + ov(560, -74, 60, 40, "#FFF3C4", .35))
        arret = bo(668, 640, 12, 400, "#4B4657", 5) + ov(674, 640, 52, 52, "#fff") + ov(674, 640, 46, 46, "#1F6FD0") + bo(648, 622, 52, 32, "#fff", 8) + bo(653, 627, 42, 13, "#1F6FD0", 3) + ov(660, 655, 5, 5, "#fff") + ov(688, 655, 5, 5, "#fff") + bo(640, 706, 68, 88, "#fff", 8) + "".join(bo(650, 718 + k * 17, 48 - (k % 2) * 14, 7, "#9FB4CC", 3) for k in range(4))
        banc = "".join(bo(860, 880 + k * 24, 940, 16, "#A8683A", 7) for k in range(3)) + bo(850, 962, 960, 20, "#C07C48", 8) + "".join(bo(a, 975, 18, 76, "#4B4657", 5) for a in (900, 1320, 1750))
        sac = ici(812, 1046, fo("M-44 -100 H44 L40 0 H-40Z", "#D9A463") + fo("M-44 -100 l11 -12 l11 12 l11 -12 l11 12 l11 -12 l11 12 l11 -12 l11 12Z", "#C48E4E") + "".join(bo(-30 + k * 11, -140 + (k * 17 % 22), 9, 46, "#FFD34D", 2) for k in range(6)) + ici(0, -44, burger(.42)))
        lampes = "".join(bo(a, 480, 10, 300, "#3F3A4C", 4) + ov(a + 5, 470, 70, 70, "#FFE2A4", .3) + ov(a + 5, 470, 22, 26, "#FFF1C8") for a in (150, 1080))
        return (degrade("c", (0, "#4A4C9C"), (.6, "#F2A08C"), (1, "#FFD9A6")) + degrade("v", (0, "#FFF0B8"), (1, "#FFB95E")) + degrade("j", (0, "#FFD75A"), (1, "#F2A91E")) + LUMIERE,
                plein("url(#c)") + etoiles(40, 5, 260) + nuage(380, 150, 1.2, .6, "#FFD3C4") + nuage(1450, 170, 1.4, .6, "#FFD3C4") + tr("M0 250 H1920 M0 300 H1920", "#3F3A55", 3, .6) + feuillage(130, 760, 1.7, ("#3F6A48", "#527F50", "#6C9A5C"), 4) + aile + petite + corps + plaque + bo(0, 750, 1920, 50, "#C9B7A6") + tr("M0 800 H1920", "#A08F82", 8) + bo(0, 804, 1920, 280, "#6A6778") + "".join(bo(40 + k * 260, 900, 130, 12, "#EFE6DA", 4, .8) for k in range(8)) + bo(610, 1010, 1310, 70, "#BFAFA2") + lampes + ECLAT + bus + arret + banc
                + trio(dict(g=dict(main="ouverte"), d=dict(angle=62, objet=burger(1.1)), rire=True), dict(qui="pixelle", g=dict(main="ouverte"), d=dict(angle=62, objet=gobelet("#FF8FB8")), rire=True, tete=-3), PERE, (1000, 1320, 1700), 1056) + sac)
