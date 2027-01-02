"""Trois familles d'icônes, chacune dans l'esprit d'un système : pix (verre), windows (objets à plat), mac (carrés doux).

Nos propres dessins, pas ceux de Microsoft ni d'Apple. Grille de 96. Ni filtre ni découpe : les barres et les dossiers (Qt) ne les affichent pas.
Une forme de formes.py sans dessin à elle ici reçoit l'habit de la famille."""
import math, re
import formes
from formes import eclaire, melange

ORIGINE = {'pix': 'turquoise', 'windows': 'jaune', 'mac': 'bleu'}  # la couleur des dossiers, sans choix de la personne
VERRE, LISERE = ('#ffffff66', '#ffffff0d', 60), ('#fffffffa', '#ffffff4d', 60)


class Dessin:
    """Les pièces d'une icône, et ses dégradés."""
    def __init__(self): self.defs, self.corps = [], []

    def g(self, a, b, ang=90):
        """Un dégradé. #RRGGBBAA : l'opacité à part, Qt ne lit pas ces couleurs-là."""
        i, x, y = f'g{len(self.defs)}', math.cos(math.radians(ang)), math.sin(math.radians(ang))
        arrets = ''.join(f'<stop offset="{n}" stop-color="{c[:7]}"' + (f' stop-opacity="{int(c[7:], 16) / 255:.2f}"' if len(c) > 7 else '') + '/>' for n, c in enumerate((a, b)))
        self.defs.append(f'<linearGradient id="{i}" x1="{.5 - x / 2:.2f}" y1="{.5 - y / 2:.2f}" x2="{.5 + x / 2:.2f}" y2="{.5 + y / 2:.2f}">{arrets}</linearGradient>')
        return f'url(#{i})'

    def haut_bas(self, a, b):
        """Le même pour toute la grille de formes.py : un dégradé à la mesure d'un trait bien droit ne s'affiche pas."""
        self.defs.append(f'<linearGradient id="g{len(self.defs)}" gradientUnits="userSpaceOnUse" x1="0" y1="12" x2="0" y2="52"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
        return f'url(#g{len(self.defs) - 1})'

    def pose(self, piece, f, reste=''): self.corps.append(piece.replace('/>', f' fill="{f}" {reste}/>')); return self
    def trait(self, d, c, e, reste=''): self.corps.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{e}" stroke-linecap="round" stroke-linejoin="round" {reste}/>'); return self
    def svg(self, taille):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{taille}" height="{taille}" viewBox="0 0 96 96"><defs>{"".join(self.defs)}</defs>{"".join(self.corps)}</svg>')


def R(x, y, l, h, r): return f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="{r}"/>'
def C(x, y, r): return f'<circle cx="{x}" cy="{y}" r="{r}"/>'
def P(d): return f'<path d="{d}"/>'


def engrenage(cx, cy, grand, petit, n, trou=0):
    o = []
    for k in range(n):
        a, q = 2 * math.pi * k / n, math.pi / n
        for da, r in ((-q * .95, petit), (-q * .52, grand), (q * .52, grand), (q * .95, petit)): o.append((cx + r * math.sin(a + da), cy - r * math.cos(a + da)))
    d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in o) + 'Z'
    return d + (f'M{cx - trou} {cy}a{trou} {trou} 0 1 0 {2 * trou} 0a{trou} {trou} 0 1 0 {-2 * trou} 0Z' if trou else '')


DOSSIER = 'M14 28a7 7 0 0 1 7-7h15c3 0 5 1 7 3l4 4h28a7 7 0 0 1 7 7v10H14z'
CARRE = 'M30 6h36c16 0 24 8 24 24v36c0 16-8 24-24 24H30C14 90 6 82 6 66V30C6 14 14 6 30 6z'
W = '#ffffff'


def signe(d, nom, x, y, taille, blanc, coupe, leger=None):
    """Une forme de formes.py, posée dans un carré de côté taille."""
    f = formes.FORMES[nom].replace('{b}', blanc).replace('{d}', leger or melange(coupe, '#FFFFFF', .62)).replace('{c}', coupe)
    d.corps.append(f'<g transform="translate({x} {y}) scale({taille / 44:.3f}) translate(-10 -10)">{f}</g>')
    return d


# --- Windows : des objets, sans carré autour

def w_globe(d):
    fuseau = 'M48 11c13 9 18 22 18 37s-5 28-18 37c-13-9-18-22-18-37s5-28 18-37z'
    d.pose(C(48, 48, 37), d.g('#3fd0c4', '#1158c7', 60)).pose(P(fuseau), W, 'opacity=".22"')
    d.trait('M13 40c22 7 48 7 70 0M13 58c22-7 48-7 70 0', W, 3.4, 'opacity=".75"').trait(fuseau, W, 3.4, 'opacity=".75"')
def w_mail(d):
    d.pose(R(22, 14, 52, 40, 5), d.g('#eaf6ff', '#b9dcfa')).trait('M31 25h34M31 34h24', '#3c8fdc', 3.5)
    d.pose(P('M10 40l38 24 38-24v34a7 7 0 0 1-7 7H17a7 7 0 0 1-7-7z'), d.g('#2a95ec', '#0c53b5')).pose(P('M10 76l32-20h12l32 20a7 7 0 0 1-7 5H17a7 7 0 0 1-7-5z'), d.g('#63c3fb', '#2385e0'))
def w_plume(d):
    d.pose(R(18, 12, 52, 72, 7), d.g('#ffffff', '#d5e3f2')).pose(R(18, 12, 52, 15, 7), d.g('#3aa0ee', '#1668c9')).trait('M28 40h32M28 50h32M28 60h18', '#8aa5c0', 3.4)
    d.pose(P('M81 38l7 7-29 29-10 3 3-10z'), d.g('#ffb52e', '#e8730c')).pose(P('M52 67l7 7-10 3z'), '#4b5563')
def w_photo(d):
    d.pose(R(10, 16, 66, 54, 9), d.g('#0f5cc0', '#0b3f92')).pose(R(18, 24, 68, 56, 9), d.g('#5cc5ff', '#1c7fe2')).pose(C(67, 41, 6.5), W)
    d.pose(P('M18 66l17-17c3-3 6-3 9 0l31 31H27a9 9 0 0 1-9-9z'), d.g('#e9f7ff', '#9bd6ff')).pose(P('M52 62l7-7c3-3 6-3 9 0l18 18a9 9 0 0 1-9 7h-7z'), '#0d57b8', 'opacity=".55"')
def w_note(d):
    d.pose(C(48, 48, 37), d.g('#ff9a3d', '#d4267d', 60)).pose(C(48, 48, 26), W, 'opacity=".16"').pose(P('M41 62V34l22-5v26a7 7 0 1 1-5-6.7V38l-12 3v21a7 7 0 1 1-5-6.7z'), W)
def w_carte(d):
    d.pose(R(22, 14, 56, 40, 7), d.g('#a68bfa', '#6a3fd6')).pose(R(10, 28, 72, 50, 8), d.g('#ffffff', '#dbe2f3')).pose(R(10, 28, 72, 12, 8), d.g('#8f6bf2', '#5b33c6'))
    d.pose(C(28, 54, 6.5), '#7a55e0').pose(P('M17 71c1-11 21-11 22 0z'), '#7a55e0').trait('M49 53h23M49 64h16', '#8c97b5', 4)
def w_sac(d):
    d.trait('M34 34v-8a14 14 0 0 1 28 0v8', '#0f6a5c', 5).pose(P('M14 32h68l-4 44a8 8 0 0 1-8 7H26a8 8 0 0 1-8-7z'), d.g('#3bdcb6', '#0b8a74')).trait('M48 44v26M35 57h26', W, 6)
def w_roue(d):
    d.pose(P(engrenage(48, 48, 39, 30, 8)), d.g('#8fa6bd', '#43586e')).pose(C(48, 48, 21), d.g('#eaf1f8', '#b9c9d9')).pose(C(48, 48, 11.5), d.g('#3aa0ee', '#1668c9'))
def w_fichiers(d):
    d.pose(P(DOSSIER), d.g('#f0b429', '#d98e0b')).pose(R(12, 34, 72, 44, 7), d.g('#ffe693', '#ffc02e')).pose(P('M26 78V68a7 7 0 0 1 7-7h30a7 7 0 0 1 7 7v10z'), d.g('#39a5f0', '#0f62c4')).pose(R(40, 68, 16, 4, 2), '#cfe9ff')


# --- Mac : un carré doux, un dégradé franc, un dessin blanc

def tuile(d, a, b):
    d.pose(P(CARRE), '#0a1830', 'opacity=".16" transform="translate(0 2)"').pose(P(CARRE), d.g(a, b))
    return d.trait('M30 6.7h36c15.5 0 23.3 7.8 23.3 23.3v36c0 15.5-7.8 23.3-23.3 23.3H30C14.5 89.3 6.7 81.5 6.7 66V30C6.7 14.5 14.5 6.7 30 6.7z', d.g('#ffffffa6', '#ffffff00'), 1.4)
def m_globe(d):
    tuile(d, '#ffffff', '#e3e8ee').pose(C(48, 48, 34), d.g('#35c2fb', '#1560e0'))
    for k in range(24): d.trait(f'M48 {16.5 if k % 3 == 0 else 17.5}v{5 if k % 3 == 0 else 3}', W, 1.5, f'opacity=".85" transform="rotate({k * 15} 48 48)"')
    d.pose(P('M67 29L52 52l-8-8z'), '#ff7a2f').pose(P('M29 67l15-23 8 8z'), W)
def m_mail(d): tuile(d, '#4cc4ff', '#1066ee').pose(R(19, 28, 58, 41, 7), W).trait('M22 32l22 19c2.5 2 5.5 2 8 0l22-19M22 66l17-16M74 66L57 50', '#1c7df0', 2.6)
def m_plume(d): tuile(d, '#ffb340', '#f0700a').pose(P('M73 20C50 22 36 34 32 56l-5 18 6-9c23-1 35-13 40-45z'), W).trait('M31 67c6-12 15-21 27-30', '#f08a1f', 2.6)
def m_photo(d):
    tuile(d, '#ffffff', '#e6ebf1').pose(R(19, 25, 58, 46, 7), d.g('#7fd3ff', '#2f8df2')).pose(C(62, 38, 6), '#ffe06b')
    d.pose(P('M19 68.500L36 48c2-2.500 5-2.500 7 0l19 23H26a7 7 0 0 1-7-2.500z'), d.g('#3ccf78', '#149a55')).pose(P('M49 71l10-13c2-2 5-2 7 0l11 10a7 7 0 0 1-7 3z'), d.g('#8be05f', '#3aae4a'))
def m_note(d): tuile(d, '#ff6a86', '#ee1f4a').pose(P('M39 64V31l28-6v32a8 8 0 1 1-5-7.400V36.500l-18 4V64a8 8 0 1 1-5-7.400z'), W)
def m_carte(d):
    tuile(d, '#9a7bff', '#5a34d8').pose(R(26, 23, 44, 30, 6), W, 'opacity=".45"').pose(R(19, 32, 58, 39, 7), W).pose(C(34, 47, 5.5), '#6a45e2')
    d.pose(P('M25 62c1-10 17-10 18 0z'), '#6a45e2').trait('M51 46h17M51 56h12', '#a99ae0', 3.4)
def m_sac(d): tuile(d, '#3fe08c', '#0c9f58').trait('M37 37v-5a11 11 0 0 1 22 0v5', W, 4).pose(P('M23 36h50l-3 32a6 6 0 0 1-6 5.500H32a6 6 0 0 1-6-5.500z'), W).trait('M48 46v18M39 55h18', '#14a862', 4.4)
def m_roue(d): tuile(d, '#c9d1d9', '#7b8793').pose(P(engrenage(48, 48, 33, 27.5, 16, 20.5)), '#3a444f', 'fill-rule="evenodd"').trait('M48 48V27M48 48l18.2 10.5M48 48L29.8 58.5', '#3a444f', 4.5).pose(C(48, 48, 7), '#3a444f')
def m_fichiers(d): tuile(d, '#4fc0ff', '#0a6fe8').pose(P('M22 35a6 6 0 0 1 6-6h12c2.5 0 4 1 5.5 2.500L49 35h19a6 6 0 0 1 6 6v5H22z'), '#cfeaff').pose(R(20, 41, 56, 29, 6), W)


# --- Pix : une forme de lumière, et devant elle une plaque de verre dépoli

def verre(d, avant, arriere, a, b, forme=''):
    """Le flou se peint : la couleur de derrière, éclaircie, passe à travers la plaque."""
    d.pose(arriere, d.g(a, b, 60), forme).pose(avant, d.g(melange(a, '#FFFFFF', .30), melange(b, '#FFFFFF', .10), 60), 'opacity=".9"')
    return d.pose(avant, d.g(*VERRE)).pose(avant, 'none', f'stroke="{d.g(*LISERE)}" stroke-width="1.7"')
def p_globe(d): verre(d, C(41, 54, 31), C(60, 37, 27), '#5ad1ff', '#2347e8').trait('M10.5 54h61M41 23.5c10 8 14 18 14 30.5s-4 22.5-14 30.5c-10-8-14-18-14-30.5s4-22.5 14-30.5z', W, 2.8)
def p_mail(d): verre(d, R(9, 32, 70, 49, 12), R(34, 13, 53, 44, 12), '#6fb8ff', '#3a50f0').trait('M18 43l20 16.5c3.500 3 8.500 3 12 0L70 43', W, 4)
def p_plume(d): verre(d, R(12, 26, 54, 58, 12), P('M87 9C62 10 45 24 39 50l-6 21 7-10c27-1 42-15 47-52z'), '#ff9f4a', '#f2497a').trait('M25 64h28M25 74h17', W, 4)
def p_photo(d): verre(d, R(9, 30, 70, 52, 13), C(66, 31, 20), '#ffc34d', '#ff6a3c').pose(P('M16 74l17-19c2.500-3 6.500-3 9 0l8 9 5-5.500c2.500-3 6-3 8.500 0L73 70c0 4-2 5-5 5H20c-2 0-3.500 0-4-1z'), W, 'opacity=".95"')
def p_note(d): verre(d, C(41, 55, 30), C(60, 36, 27), '#ff8ad8', '#7a35f0').pose(P('M36 67V43l19-4.500v22.500a6 6 0 1 1-4-5.700V47l-11 2.600V67a6 6 0 1 1-4-5.700z'), W)
def p_carte(d): verre(d, R(8, 34, 72, 47, 12), R(28, 15, 59, 42, 12), '#a98aff', '#6a2fe0').pose(C(27, 52, 6), W).pose(P('M17 71c1-12 19-12 20 0z'), W).trait('M48 51h20M48 63h13', W, 4)
def p_sac(d): verre(d, R(10, 32, 54, 52, 15), R(36, 12, 50, 48, 15), '#52d98a', '#0c8f6c').trait('M37 46v24M25 58h24', W, 5)
def p_roue(d): verre(d, C(41, 55, 29), P(engrenage(57, 39, 33, 25, 8)), '#8fa9c8', '#3d5a86').trait('M27 47h13M51 47h4M27 63h3M41 63h14', W, 3.6).pose(C(46, 47, 4.6), 'none', f'stroke="{W}" stroke-width="3.2"').pose(C(36, 63, 4.6), 'none', f'stroke="{W}" stroke-width="3.2"')
def p_fichiers(d): p_dossier(d, '#3ff0d2', '#0a8f9e').trait('M38 67h20', W, 4.5)
def p_dossier(d, a, b): return verre(d, R(10, 36, 76, 44, 11), P('M18 26a9 9 0 0 1 9-9h13c3 0 6 1 8 3.500l4 4.500h17a9 9 0 0 1 9 9v26H18z'), a, b)


DESSINS = {f: {n: globals()[f'{f[0]}_{n}'] for n in ('globe', 'mail', 'plume', 'photo', 'note', 'carte', 'sac', 'roue')} | {'dossier': globals()[f'{f[0]}_fichiers']} for f in ORIGINE}


# La corbeille, seule sur le bureau de chacun : un bac évasé, son bord, et des feuilles quand elle est pleine.
BAC = 'M21 34h54l-5.5 45a9 9 0 0 1-9 8h-25a9 9 0 0 1-9-8z'
FEUILLES = (('M27 36l-3-17 17-5 8 22z', '#ffffff', '#cfdbe8'), ('M42 36l5-24 20 5-3 19z', '#ffffff', '#b9c9da'), ('M60 36l4-14 12 4-4 10z', '#8fd0ff', '#4a9be8'))


def corbeille(famille, pleine, taille=64):
    d = Dessin()
    if pleine:
        for trace, a, b in FEUILLES: d.pose(P(trace), d.g(a, b))
    if famille == 'pix': verre(d, P(BAC), R(15, 26, 66, 12, 6), '#9db8d8', '#47648f')
    elif famille == 'mac': d.pose(P(BAC), d.g('#f4f7fa', '#aab6c2')).pose(R(16, 28, 64, 9, 4.5), d.g('#ffffff', '#c3ccd6'))
    else: d.pose(P(BAC), d.g('#dcebf8', '#8fb2d2')).pose(R(16, 27, 64, 10, 3), d.g('#f6fbff', '#b4cde3'))
    return d.trait('M37 47l2.5 29M48 47v29.01M59 47l-2.5 29', W if famille == 'pix' else '#7d93a8', 3.4).svg(taille)


def icone(famille, nom, fond, taille=64):
    """Une icône entière : son dessin à elle, sinon la forme de formes.py à la façon de la famille."""
    d = Dessin()
    if nom in DESSINS[famille]: DESSINS[famille][nom](d)
    elif famille == 'mac': signe(tuile(d, eclaire(fond, .2), fond), nom, 20, 20, 56, W, fond)
    elif famille == 'windows': signe(d, nom, 6, 6, 84, d.haut_bas(eclaire(fond, .2), fond), W, melange(fond, '#FFFFFF', .45))
    else: signe(verre(d, R(8, 26, 60, 60, 17), R(34, 9, 54, 54, 17), eclaire(fond, .24), fond), nom, 15, 33, 46, W, melange(fond, '#FFFFFF', .08))
    return re.sub(r'(\.\d)0+(?=\D)', r'\1', d.svg(taille))


def dossier(famille, marque=None, base=None, taille=64):
    """Un dossier ; base : la couleur choisie par la personne, sinon celle de la famille."""
    d = Dessin()
    if famille == 'windows':
        derriere, devant = (('#f0b429', '#d98e0b'), ('#ffe693', '#ffc02e')) if not base else ((melange(base, '#000000', .12), melange(base, '#000000', .28)), (eclaire(base, .24), eclaire(base, .05)))
        d.pose(P(DOSSIER), d.g(*derriere)).pose(R(20, 31, 56, 30, 4), W, 'opacity=".9"').pose(R(12, 38, 72, 40, 7), d.g(*devant))
        encre = melange(base or '#d98e0b', '#000000', .35)
        if marque: signe(d, marque, 34, 44, 28, encre, devant[1], melange(encre, '#FFFFFF', .35))
    elif famille == 'mac':
        derriere, devant = (('#4aa9ea', '#2f8fd8'), ('#8fd3fb', '#4fb0ef')) if not base else ((base, melange(base, '#000000', .18)), (eclaire(base, .24), eclaire(base, .06)))
        d.pose(P(DOSSIER), d.g(*derriere)).pose(R(12, 31, 72, 48, 7), d.g(*devant)).trait('M19 32h58', W, 1.6, 'opacity=".7"')
        encre = melange(base or '#2f8fd8', '#000000', .22)
        if marque: signe(d, marque, 33, 40, 30, encre, devant[1], melange(encre, devant[1], .4))
    else:
        p_dossier(d, *(('#3ff0d2', '#0a8f9e') if not base else (eclaire(base, .2), base)))
        if marque: signe(d, marque, 33, 43, 30, W, melange(base or '#0a8f9e', '#FFFFFF', .2))
    return d.svg(taille)
