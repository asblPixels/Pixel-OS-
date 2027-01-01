"""Dix fonds sobres pour le travail. Le nom « PIXEL OS » y est dessiné trait par trait, puis fondu dans chaque décor."""
import math, re
from famille import bo, fo, ici, ov, tr

VIF, PALE = "#2FD3B8", "#8FF3E0"
# Chaque lettre tient dans 100 de haut : (largeur, tracé). Le O reprend le carré du logo, le E n'a que ses trois barres.
LETTRES = {
    "P": (62, "M0 100 V0 H44 Q62 0 62 18 V38 Q62 56 44 56 H0"), "I": (0, "M0 0 V100"), "X": (66, "M0 0 L66 100 M66 0 L0 100"),
    "E": (54, "M0 0 H54 M0 50 H54 M0 100 H54"), "L": (52, "M0 0 V82 Q0 100 18 100 H52"),
    "O": (68, "M18 0 H50 Q68 0 68 18 V82 Q68 100 50 100 H18 Q0 100 0 82 V18 Q0 0 18 0Z"),
    "S": (60, "M60 0 H18 Q0 0 0 18 V32 Q0 50 18 50 H42 Q60 50 60 68 V82 Q60 100 42 100 H0"),
}

# Les mêmes en points, deux d'épaisseur sur douze de haut.
HAUT, CREUX, GAUCHE = "11111111", "11....11", "11......"
POINTS = {
    "P": ["1111111.", HAUT] + [CREUX] * 3 + [HAUT, "1111111."] + [GAUCHE] * 5, "I": ["11"] * 12,
    "X": [CREUX] * 2 + [".11..11."] * 2 + ["..1111.."] + ["...11..."] * 2 + ["..1111.."] + [".11..11."] * 2 + [CREUX] * 2,
    "E": [HAUT] * 2 + ["." * 8] * 3 + [HAUT] * 2 + ["." * 8] * 3 + [HAUT] * 2, "L": [GAUCHE] * 10 + [HAUT, ".1111111"],
    "O": [".111111.", HAUT] + [CREUX] * 8 + [HAUT, ".111111."], "S": [".1111111", HAUT] + [GAUCHE] * 3 + ["1111111.", ".1111111"] + ["......11"] * 3 + [HAUT, "1111111."],
}


def traces(ecart=40, mot=74):
    x, sortie = 0, []
    for c in "PIXEL OS":
        if c == " ": x += mot - ecart; continue
        l, d = LETTRES[c]
        sortie.append((x, d)); x += l + ecart
    return sortie, x - ecart


def tag(cx, cy, h, encre, trait=9, pixel=VIF, plus="", ecart=40):
    """Le nom, centré en (cx, cy), de hauteur h, suivi du petit pixel du logo."""
    lettres, large = traces(ecart)
    e = h / 100
    teinte = encre if callable(encre) else lambda x: encre  # une couleur, ou une couleur selon la place de la lettre
    s = "".join(f'<path d="{d}" transform="translate({x} 0)" stroke="{teinte((x + 30) / large)}"/>' for x, d in lettres)
    fin = f'<rect x="{large + 20}" y="{-trait / 2}" width="15" height="19" rx="4.5" fill="{pixel}"/>' if pixel else ""
    return (f'<g transform="translate({cx - large * e / 2:.1f} {cy - h / 2:.1f}) scale({e})" {plus}>'
            f'<g fill="none" stroke-width="{trait}" stroke-linejoin="round">{s}</g>{fin}</g>')


def dedans(x, y, marge=7):
    """Vrai si le point (dans le repère des lettres, 100 de haut) touche un trait : sert aux trames de points et de lignes."""
    for x0, d in traces()[0]:
        for (a, b), (c, f) in segments(d):
            a, c = a + x0, c + x0
            u = max(0, min(1, ((x - a) * (c - a) + (y - b) * (f - b)) / (((c - a) ** 2 + (f - b) ** 2) or 1)))
            if math.hypot(x - a - u * (c - a), y - b - u * (f - b)) < marge: return True
    return False


def segments(d):
    """Les traits d'une lettre, les arrondis ramenés à leurs deux bouts."""
    p, debut, sortie = (0, 0), (0, 0), []
    for c, v in re.findall(r"([MHVLQZ])([^MHVLQZ]*)", d):
        n = [float(k) for k in v.split()]
        q = {"M": lambda: tuple(n), "L": lambda: tuple(n), "H": lambda: (n[0], p[1]), "V": lambda: (p[0], n[0]), "Q": lambda: tuple(n[2:]), "Z": lambda: debut}[c]()
        if c == "M": debut = q
        else: sortie.append((p, q))
        p = q
    return sortie


def installe(SCENES, degrade, plein):
    def scene(nom):
        def pose(f): SCENES[nom] = f; return f
        return pose
    def biais(nom, *arrets, sens=(0, 0, 1, 1)):
        return f'<linearGradient id="{nom}" x1="{sens[0]}" y1="{sens[1]}" x2="{sens[2]}" y2="{sens[3]}">' + "".join(f'<stop offset="{o}" stop-color="{c[:7]}" stop-opacity="{int(c[7:] or "ff", 16) / 255:.2f}"/>' for o, c in arrets) + '</linearGradient>'
    def flou(nom, f): return f'<filter id="{nom}" filterUnits="userSpaceOnUse" x="-600" y="-600" width="3200" height="2400"><feGaussianBlur stdDeviation="{f}"/></filter>'
    def ombre(nom, y, f, c, o): return f'<filter id="{nom}" filterUnits="userSpaceOnUse" x="-600" y="-600" width="3200" height="2400"><feDropShadow dx="0" dy="{y}" stdDeviation="{f}" flood-color="{c}" flood-opacity="{o}"/></filter>'
    def g(s, f): return f'<g filter="url(#{f})">{s}</g>'

    @scene("Horizon")
    def _():
        return (degrade("c", (0, "#05080D"), (.7, "#0A141C"), (1, "#0D2029")) + degrade("h", (0, "#2FD3B8aa"), (.45, "#1E7F8C3a"), (1, "#1E7F8C00"), rad=(960, 860, 860))
                + degrade("s", (0, "#0B1A22"), (.25, "#060B11"), (1, "#04070B")) + flou("f", 26) + flou("f2", 5)
                + biais("b", (0, "#2FD3B800"), (.3, "#2FD3B8"), (.5, "#F2FFFC"), (.7, "#2FD3B8"), (1, "#2FD3B800"), sens=(0, 0, 1, 0)),
                plein("url(#c)") + f'<g style="mix-blend-mode:screen"><g transform="translate(960 800) scale(1 .42) translate(-960 -860)">{ov(960, 860, 860, 860, "url(#h)")}</g></g>'
                + g(f'<circle cx="960" cy="2990" r="2210" fill="none" stroke="url(#b)" stroke-width="34" opacity=".75"/>', "f")
                + '<circle cx="960" cy="2990" r="2210" fill="url(#s)"/>' + g('<circle cx="960" cy="2990" r="2210" fill="none" stroke="url(#b)" stroke-width="7"/>', "f2")
                + '<circle cx="960" cy="2990" r="2210" fill="none" stroke="url(#b)" stroke-width="2.5"/>'
                + tag(960, 470, 74, "#EAF6F4", 8))

    @scene("Graphite")
    def _():
        carre = 'x="860" y="250" width="900" height="900" rx="188"'
        return (biais("c", (0, "#1A1D21"), (1, "#0D0F12")) + biais("k", (0, "#2A2F35"), (.5, "#191C20"), (1, "#121417")) + biais("r", (0, "#FFFFFF8c"), (.25, "#FFFFFF1c"), (.6, "#FFFFFF05"), (1, "#FFFFFF22"))
                + biais("v", (0, "#4BE6CB"), (1, "#1B9E8A")) + ombre("o", 40, 60, "#000000", .55) + degrade("l", (0, "#2FD3B830"), (1, "#2FD3B800"), rad=(1800, 130, 620)),
                plein("url(#c)") + plein("url(#l)") + g(f'<rect {carre} fill="url(#k)"/>', "o") + f'<rect {carre} fill="none" stroke="url(#r)" stroke-width="2.5"/>'
                + g('<rect x="1800" y="-96" width="300" height="375" rx="94" fill="url(#v)"/>', "o")
                + tag(1310, 700, 62, "#C9D0D6", 7))

    @scene("Porcelaine")
    def _():
        return (biais("c", (0, "#FFFFFF"), (1, "#E3E8ED")) + biais("k", (0, "#FFFFFF"), (1, "#EAEEF2")) + biais("v", (0, "#5FEBD3"), (1, "#27BFA6")) + ombre("o", 34, 44, "#6F8194", .30) + ombre("p", 16, 18, "#1C8F7D", .35) + flou("f", 1.2),
                plein("url(#c)") + g('<rect x="1010" y="330" width="560" height="560" rx="117" fill="url(#k)"/>', "o") + '<rect x="1011" y="331" width="558" height="558" rx="116" fill="none" stroke="#fff" stroke-width="3"/>'
                + g('<rect x="1640" y="72" width="187" height="234" rx="58" fill="url(#v)"/>', "p")
                # en creux : un reflet dessous, l'encre dessus
                + tag(1290, 612, 46, "#FFFFFF", 9, "#fff", 'style="translate:0 2px"') + tag(1290, 610, 46, "#8795A3", 9))

    @scene("Faisceau")
    def _():
        return (degrade("c", (0, "#07090F"), (1, "#0B1119")) + biais("b", (0, "#8FF3E000"), (.5, "#8FF3E0"), (1, "#8FF3E000"), sens=(0, 0, 0, 1)) + degrade("h", (0, "#2FD3B84d"), (.4, "#1C6E8A2e"), (1, "#1C6E8A00"), rad=(1340, 540, 720)) + flou("f", 40) + flou("f2", 6),
                plein("url(#c)") + f'<g transform="translate(1340 540) scale(.62 1.25) translate(-1340 -540)">{ov(1340, 540, 720, 720, "url(#h)")}</g>'
                + g(bo(1322, 60, 36, 400, "url(#b)", 18, .8) + bo(1322, 620, 36, 400, "url(#b)", 18, .8), "f") + g(bo(1334, 40, 12, 400, "url(#b)", 6), "f2") + g(bo(1334, 640, 12, 400, "url(#b)", 6), "f2") + bo(1338.5, 30, 3, 420, "url(#b)") + bo(1338.5, 630, 3, 420, "url(#b)")
                + tag(1340, 540, 92, lambda x: "#FFFFFF" if abs(x - .5) < .16 else "#C4DEDD" if abs(x - .5) < .36 else "#7F97A0", 7, PALE))

    @scene("Ondes")
    def _():
        voile = lambda i: fo(f"M-40 {700 + i * 62} C{380 + i * 46} {420 + i * 92} {860 + i * 26} {1010 + i * 34} {1290 + i * 18} {640 + i * 74} S{1800 + i * 10} {170 + i * 118} 1980 {250 + i * 126} V1140 H-40Z", f"url(#v{i})")
        couleurs = (("#1B4C7A", "#0F2B4B"), ("#1A6B8C", "#103653"), ("#1C8F98", "#11465F"), ("#25B3A4", "#125468"), ("#2FD3B8", "#14616E"))
        return (biais("c", (0, "#0A1626"), (1, "#123252")) + "".join(biais(f"v{i}", (0, b), (.62, a), (1, b)) for i, (a, b) in enumerate(couleurs)) + ombre("o", -14, 26, "#04101C", .5),
                plein("url(#c)") + "".join(g(voile(i), "o") for i in range(5)) + tag(1520, 990, 50, "#F1FFFC", 8, "#F1FFFC"))

    @scene("Trame")
    def _():
        pas, c0, l0 = 12, 58, 39
        lus, c = set(), c0
        for lettre in "PIXEL OS":
            if lettre == " ": c += 5; continue
            rangs = POINTS[lettre]
            lus |= {(c + i, l0 + j) for j, r in enumerate(rangs) for i, v in enumerate(r) if v == "1"}
            c += len(rangs[0]) + 4
        vifs = {(c - 1 + i, l0 + j) for i in (0, 1) for j in (0, 1, 2)}
        points = "".join(f'<circle cx="{i * pas}" cy="{j * pas}" r="{4.5 if (i, j) in lus | vifs else max(.5, 1.8 - math.hypot((i * pas - 1240) / 1000, (j * pas - 540) / 560) * 1.1):.2f}" '
                         f'fill="{"#EFFFFB" if (i, j) in lus else VIF if (i, j) in vifs else "#3C5566"}"/>' for j in range(91) for i in range(161))
        return (degrade("c", (0, "#14202B"), (1, "#0A1017"), rad=(1240, 540, 1150)), plein("url(#c)") + points)

    @scene("Lignes")
    def _():
        pas, e, x0, y0 = 10, 1.6, 620, 465
        s = ""
        for j in range(0, 109):
            y, x, d = j * pas, 0, ""
            while x <= 1920:
                creux = 5 if dedans((x - x0) / e, (y - y0) / e, 7.5) else 0
                d += f"{'L' if d else 'M'}{x} {y - creux} "; x += 4
            s += f'<path d="{d}" fill="none" stroke="url(#t)" stroke-width="1.5"/>'
            # le trait s'épaissit dans les lettres
            x = 0
            while x <= 1920:
                if dedans((x - x0) / e, (y - y0) / e, 7.5):
                    a = x
                    while dedans((x - x0) / e, (y - y0) / e, 7.5): x += 2
                    s += bo(a, y - 7.6, x - a, 5.2, "#22303B", 2.6)
                x += 2
        fin = x0 + (traces()[1] + 20) * e
        return (biais("c", (0, "#F7F9FA"), (1, "#DFE6EA")) + '<linearGradient id="t" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1920" y2="0"><stop offset="0" stop-color="#B4C0C9" stop-opacity=".35"/><stop offset=".5" stop-color="#8EA0AD"/><stop offset="1" stop-color="#B4C0C9" stop-opacity=".35"/></linearGradient>',
                plein("url(#c)") + s + bo(fin, y0 - 12, 23, 29, "#19B89D", 7))

    @scene("Verre dépoli")
    def _():
        plaque = lambda x, y, l, h, a: f'<g transform="rotate({a} {x + l / 2} {y + h / 2})"><rect x="{x}" y="{y}" width="{l}" height="{h}" rx="86" fill="url(#p)"/><rect x="{x + 1}" y="{y + 1}" width="{l - 2}" height="{h - 2}" rx="85" fill="none" stroke="url(#r)" stroke-width="2"/></g>'
        return (biais("c", (0, "#0E1A2B"), (1, "#0A2A33")) + flou("f", 90) + biais("p", (0, "#FFFFFF2e"), (1, "#FFFFFF0a")) + biais("r", (0, "#FFFFFFb0"), (.4, "#FFFFFF20"), (1, "#FFFFFF50")) + ombre("o", 30, 50, "#02080E", .4),
                plein("url(#c)") + g(ov(1480, 330, 330, 300, "#2FD3B8", .85) + ov(1000, 820, 380, 260, "#2C6BD1", .8) + ov(1720, 900, 260, 220, "#1B8F9E", .8) + ov(420, 180, 300, 200, "#1D3F73", .7), "f")
                + g(plaque(1120, 140, 620, 620, 14), "o") + g(plaque(860, 360, 900, 420, 0), "o") + tag(1310, 570, 78, "#FFFFFF", 8, PALE))

    @scene("Aube")
    def _():
        return (degrade("c", (0, "#DCE6EE"), (.55, "#F3EDE8"), (1, "#F8DECF")) + degrade("s", (0, "#FFFFFF"), (.55, "#FFE9DC"), (1, "#F9C9B0")) + degrade("a", (0, "#FFFFFFcc"), (1, "#FFFFFF00"), rad=(1330, 560, 620))
                + degrade("m", (0, "#B9CCD6"), (1, "#DCE3E6")) + degrade("n", (0, "#7FA3B0"), (1, "#B5CBD2")) + degrade("k", (0, "#35606E"), (1, "#5D8B97")),
                plein("url(#c)") + plein("url(#a)") + ov(1330, 560, 270, 270, "url(#s)")
                + fo("M-20 800 C360 700 700 760 1040 790 S1620 690 1940 740 V1100 H-20Z", "url(#m)") + fo("M-20 900 C420 820 800 930 1200 880 S1700 830 1940 870 V1100 H-20Z", "url(#n)") + fo("M-20 1000 C480 930 900 1030 1320 985 S1780 960 1940 975 V1100 H-20Z", "url(#k)")
                + tag(1330, 560, 46, "#3A5661", 8, "#19B89D"))

    @scene("Façade")
    def _():
        pans = ""
        for i in range(9):  # des lames verticales, la lumière vient de la gauche
            x = 700 + i * 150
            pans += fo(f"M{x} -20 H{x + 96} V1100 H{x}Z", "url(#a)") + fo(f"M{x + 96} -20 H{x + 150} V1100 H{x + 96}Z", "url(#b)")
        pans += bo(700, -20, 2, 1120, "#fff", 0, .9)
        return (biais("c", (0, "#F4F6F7"), (1, "#D9DFE3")) + biais("a", (0, "#FBFCFC"), (1, "#E8ECEF"), sens=(0, 0, 1, 0)) + biais("b", (0, "#AEBBC4"), (1, "#CBD4DA"), sens=(0, 0, 1, 0)) + degrade("l", (0, "#FFFFFF00"), (1, "#8FA2AE55")) + ombre("o", 26, 34, "#4B5D6A", .38)
                + biais("v", (0, "#3ADCC2"), (1, "#1AA892")),
                plein("url(#c)") + pans + plein("url(#l)") + g(bo(850, 428, 900, 224, "#26313B", 46), "o") + '<rect x="851" y="429" width="898" height="222" rx="45" fill="none" stroke="#fff" stroke-opacity=".16" stroke-width="2"/>'
                + tag(1286, 540, 76, "#F2F6F7", 8) + bo(850, 700, 900, 8, "url(#v)", 4))


NOMS = ["Horizon", "Graphite", "Porcelaine", "Faisceau", "Ondes", "Trame", "Lignes", "Verre dépoli", "Aube", "Façade"]
