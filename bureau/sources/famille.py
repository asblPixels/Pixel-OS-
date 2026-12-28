"""La famille de Pix : Grospix, l'ancien, la bourgmestre (un robot inventé, qui ne représente personne) et leurs accessoires."""


def tr(d, c, l=8, o=1): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{l}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def fo(d, c, o=1): return f'<path d="{d}" fill="{c}" opacity="{o}"/>'
def bo(x, y, w, h, c, r=0, o=1): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" opacity="{o}"/>'
def ov(x, y, a, b, c, o=1): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" opacity="{o}"/>'
def ici(x, y, s, e=1, r=0): return f'<g transform="translate({x} {y}) rotate({r}) scale({e})">{s}</g>'


def grospix(**k):
    """Grospix, l'ancien : plus rond, casquette plate, moustache blanche, lunettes et bretelles. Il prend son temps."""
    casquette = (fo("M-150 96 C-176 14 -96 -34 6 -36 C110 -38 178 6 154 92 Q0 44 -150 96Z", "#6B4A35") + tr("M-92 -4 Q-60 40 -70 74 M0 -34 V58 M92 -8 Q64 36 72 70", "#543826", 4, .8) + "".join(tr(f"M{x} {y} l22 10", "#8A6348", 4, .6) for x, y in ((-120, 40), (-50, 10), (24, 6), (100, 34), (-30, 40), (50, 38)))
                 + fo("M-132 92 Q0 34 134 90 Q150 118 112 116 Q0 74 -112 118 Q-150 120 -132 92Z", "#4E3323") + ov(4, -36, 15, 8, "#4E3323"))
    lunettes = "".join(f'<circle cx="{c * 67}" cy="206" r="54" fill="#CFF3FF" fill-opacity=".10" stroke="#D9B45B" stroke-width="8"/>' for c in (-1, 1)) + tr("M-14 200 Q0 188 14 200", "#D9B45B", 8)
    sourcils = "".join(fo(f"M{c * 28} 140 Q{c * 66} 112 {c * 110} 142 Q{c * 114} 154 {c * 100} 153 Q{c * 66} 136 {c * 36} 156 Q{c * 22} 152 {c * 28} 140Z", "#F4F1EA") for c in (-1, 1))
    moustache = fo("M0 244 C-22 226 -52 238 -66 260 C-78 276 -98 274 -104 264 C-100 296 -52 302 -26 280 Q-10 268 0 264 Q10 268 26 280 C52 302 100 296 104 264 C98 274 78 276 66 260 C52 238 22 226 0 244Z", "#F7F4EE") + tr("M-20 252 Q-46 262 -62 282 M20 252 Q46 262 62 282", "#D9D3C6", 4)
    bretelles = fo("M-72 316 L-46 316 L-40 440 H-66Z M72 316 L46 316 L40 440 H66Z", "#7A2E2A") + bo(-130, 436, 260, 100, "#4A5A78") + ov(-53, 446, 7, 7, "#E9C46A") + ov(53, 446, 7, 7, "#E9C46A")
    return {**dict(qui="grospix", large=1.24, tete=2, habits=bretelles, chapeau=sourcils + lunettes + moustache + casquette), **k}


def burger(e=1):
    return ici(0, -18, bo(-62, 10, 124, 24, "#D98E3A", 11) + bo(-66, -4, 132, 16, "#6B3A20", 8) + fo("M-70 -6 H70 L48 12 L30 -4 L8 14 L-18 -4 L-44 10Z", "#FFC629") + tr("M-68 -12 q11 11 22 0 t22 0 t22 0 t22 0 t22 0 t22 0", "#6FBF4B", 10) + fo("M-66 -18 C-66 -80 66 -80 66 -18Z", "#E9A44C") + "".join(ov(x, y, 5, 3.4, "#FFF1D0") for x, y in ((-34, -44), (-8, -56), (20, -50), (40, -34), (4, -36), (-20, -30))), e)
def gobelet(c):
    return tr("M10 -60 L24 -128", "#E2314F", 9) + fo("M-38 -62 H38 L28 60 H-28Z", c) + bo(-44, -72, 88, 16, "#fff", 7) + bo(-34, -20, 68, 26, "#fff", 4, .85)
CANNE = tr("M0 -30 V196", "#7A4F2E", 15) + tr("M0 -28 q0 -44 38 -40 q18 4 18 24", "#7A4F2E", 15)
ECHARPE = fo("M-86 322 L-52 316 L92 462 L74 492Z", "#1E1E26") + fo("M-74 319 L-60 317 L86 471 L79 482Z", "#FFD21F") + fo("M-64 317 L-52 316 L92 462 L86 472Z", "#E2314F")
BOURGMESTRE = dict(qui="violette", g=dict(main="ouverte", angle=4), d=dict(angle=-40), rire=True, tete=-3, devant=ECHARPE, chapeau=ov(0, 84, 214, 32, "#F6E3B4") + fo("M-118 80 C-114 -34 114 -34 118 80 Q0 104 -118 80Z", "#FFF0C9") + fo("M-120 56 Q0 84 120 56 L119 80 Q0 106 -119 80Z", "#FF4FA3") + "".join(fo(f"M{c * 14} 172 Q{c * 68} 142 {c * 124} 168 Q{c * 122} 238 {c * 70} 240 Q{c * 20} 236 {c * 14} 172Z", "#FF4FA3", .55) + tr(f"M{c * 14} 172 Q{c * 68} 142 {c * 124} 168 Q{c * 122} 238 {c * 70} 240 Q{c * 20} 236 {c * 14} 172Z", "#E0207F", 8) for c in (-1, 1)) + tr("M-14 176 H14", "#E0207F", 8))
