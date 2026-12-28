"""Les icônes de Pixel OS : des formes pleines, deux tons de blanc sur une couleur franche. Tout est vectoriel.

Grille de 64. {b} : blanc, {d} : blanc léger, {c} : la couleur du fond, pour les découpes."""
import colorsys

VERT, ENCRE, BLEU, VIOLET, ORANGE, ROUGE, CIEL, GRIS, ROSE = '#0E7F6C', '#2B333D', '#3F57D6', '#7C45CF', '#C2570C', '#D0334B', '#1B74C4', '#566577', '#C22F7E'


def trait(d, ton='{c}', e=3.5): return f'<path d="{d}" fill="none" stroke="{ton}" stroke-width="{e}" stroke-linecap="round" stroke-linejoin="round"/>'
def plein(d, ton='{b}'): return f'<path d="{d}" fill="{ton}"/>'
def bloc(x, y, l, h, r=3, ton='{b}'): return f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="{r}" fill="{ton}"/>'
def rond(x, y, r, ton='{b}'): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{ton}"/>'


DENTS = ''.join(f'<rect x="28.5" y="14" width="7" height="9" rx="2.5" fill="{{b}}" transform="rotate({a} 32 32)"/>' for a in range(0, 360, 45))
RAYONS = ''.join(f'<rect x="30" y="13" width="4" height="7" rx="2" fill="{{b}}" transform="rotate({a} 32 32)"/>' for a in range(0, 360, 45))
FEUILLE = 'M20 13h16l10 10v24a4 4 0 0 1-4 4H20a4 4 0 0 1-4-4V17a4 4 0 0 1 4-4z'

FORMES = {
    # Nos logiciels
    'globe': rond(32, 32, 17) + '<ellipse cx="32" cy="32" rx="7.5" ry="17" fill="none" stroke="{c}" stroke-width="3"/>' + trait('M15.5 32h33', e=3),
    'mail': bloc(14, 19, 36, 27, 6, '{d}') + plein('M14 25a6 6 0 0 1 6-6h24a6 6 0 0 1 6 6l-15.5 11a4.5 4.5 0 0 1-5 0z'),
    'dossier': plein('M14 21a4 4 0 0 1 4-4h8.5a4 4 0 0 1 3 1.4L32 21h14a4 4 0 0 1 4 4v8H14z', '{d}') + bloc(14, 26, 36, 22, 5),
    'plume': plein('M49 14C31 15 20 25 18.5 41l4.5 4.5C39 44 48 33 49 14z') + trait('M15.5 49L36 28', '{b}') + trait('M23 41L37 27', e=3),
    'grille': bloc(14, 15, 36, 34, 6) + bloc(19, 26, 8, 7, 2, '{c}') + bloc(30, 26, 15, 7, 2, '{c}') + bloc(19, 36, 8, 7, 2, '{c}') + bloc(30, 36, 15, 7, 2, '{c}'),
    'diapo': bloc(13, 15, 38, 26, 5) + trait('M32 41v7M24 50h16', '{d}', 4) + bloc(21, 29, 5, 7, 2, '{c}') + bloc(29.5, 24, 5, 12, 2, '{c}') + bloc(38, 20, 5, 16, 2, '{c}'),
    'photo': bloc(13, 16, 38, 32, 6) + rond(23, 25.5, 3.5, '{c}') + plein('M18 42l9-10.5a2 2 0 0 1 3 0l4 4.5 4.5-5.5a2 2 0 0 1 3 0L47 38v3a2 2 0 0 1-2 2H18.5z', '{c}'),
    'note': plein('M25 18.5a3 3 0 0 1 2.3-2.9l16-3.6A3 3 0 0 1 47 15v24h-5V22l-12 2.7V44h-5z') + '<ellipse cx="22.5" cy="44" rx="7.5" ry="6" fill="{b}"/><ellipse cx="39.5" cy="39.5" rx="7.5" ry="6" fill="{b}"/>',
    'video': bloc(12, 17, 40, 30, 7) + plein('M28 25.5v13a1.5 1.5 0 0 0 2.3 1.3l10-6.5a1.5 1.5 0 0 0 0-2.6l-10-6.5a1.5 1.5 0 0 0-2.3 1.3z', '{c}'),
    'sac': trait('M24 24v-2a8 8 0 0 1 16 0v2', '{d}', 4) + plein('M16.5 26a3 3 0 0 1 3-3h25a3 3 0 0 1 3 3l1.5 19a5 5 0 0 1-5 5H20a5 5 0 0 1-5-5z') + trait('M32 30v12M26 36h12', e=4),
    'roue': DENTS + '<circle cx="32" cy="32" r="11" fill="none" stroke="{b}" stroke-width="7"/>',
    'carte': bloc(12, 17, 40, 30, 6) + rond(23, 27.5, 4.5, '{c}') + plein('M15.5 41c0-9 15-9 15 0z', '{c}') + trait('M36 27h10M36 34h10M36 41h6', e=3),
    'calc': bloc(17, 12, 30, 40, 6) + bloc(22, 17, 20, 8, 2.5, '{c}') + ''.join(rond(x, y, 2.4, '{c}') for x in (24.5, 32, 39.5) for y in (32, 39, 46)),
    'impr': bloc(21, 13, 22, 12, 3, '{d}') + bloc(12, 23, 40, 18, 6) + bloc(20, 34, 24, 17, 3) + trait('M25 40h14M25 45h9', e=3) + rond(45, 29, 2, '{c}'),
    'scan': trait('M15 24v-5a4 4 0 0 1 4-4h5M40 15h5a4 4 0 0 1 4 4v5M49 40v5a4 4 0 0 1-4 4h-5M24 49h-5a4 4 0 0 1-4-4v-5', '{b}', 4) + bloc(22, 22, 20, 20, 3, '{d}') + trait('M14 32h36', '{b}', 4),
    'aide': plein('M32 13c11.6 0 20 7.3 20 17s-8.4 17-20 17c-2 0-3.9-.2-5.7-.6L17.5 51a1 1 0 0 1-1.4-1.2l2-6.9C14.3 39.8 12 35.2 12 30c0-9.7 8.4-17 20-17z') + trait('M27 25.5a5 5 0 1 1 7.5 4.3c-1.7 1-2.5 1.9-2.5 3.7', e=3.6) + rond(32, 39.5, 2.2, '{c}'),
    'cam': plein('M23 18.5l2-3a3 3 0 0 1 2.5-1.5h9a3 3 0 0 1 2.5 1.5l2 3h5a5 5 0 0 1 5 5V43a5 5 0 0 1-5 5H18a5 5 0 0 1-5-5V23.5a5 5 0 0 1 5-5z') + rond(32, 32.5, 9, '{c}') + rond(32, 32.5, 5),
    # Les réglages
    'demi': '<circle cx="32" cy="32" r="16" fill="none" stroke="{b}" stroke-width="4"/>' + plein('M32 16a16 16 0 0 1 0 32z'),
    'fenetres': bloc(13, 15, 38, 34, 6) + bloc(18, 25, 12, 19, 2.5, '{c}') + bloc(33, 25, 13, 8, 2.5, '{c}') + bloc(33, 36, 13, 8, 2.5, '{c}') + rond(20, 20, 1.6, '{c}') + rond(25, 20, 1.6, '{c}'),
    'gouttes': rond(32, 24, 10) + rond(24, 38, 10, '{d}') + rond(40, 38, 10, '{d}'),
    'eclair': plein('M35.5 12L18 34.5a1.5 1.5 0 0 0 1.2 2.5H30l-2.5 14a1 1 0 0 0 1.8.8L46.5 29a1.5 1.5 0 0 0-1.2-2.5H35l2.3-13.7a1 1 0 0 0-1.8-.8z'),
    'oeil': plein('M11.5 32c8.5-18 32.5-18 41 0-8.5 18-32.5 18-41 0z') + rond(32, 32, 8, '{c}') + rond(32, 32, 3.6),
    'cle': plein('M46.7 18.5l-6.2 6.2-4.7-1.5-1.5-4.7 6.2-6.2a11.5 11.5 0 0 0-14.7 14.2L13.5 38.8a5.6 5.6 0 0 0 7.9 7.9l12.3-12.3a11.5 11.5 0 0 0 13-15.9z') + rond(17.8, 42.5, 2, '{c}'),
    'plus': bloc(14, 14, 16, 16, 5) + bloc(14, 34, 16, 16, 5) + bloc(34, 34, 16, 16, 5) + trait('M42 15v14M35 22h14', '{b}', 4.5),
    'boucle': trait('M46.5 25A16 16 0 0 0 17 27.5M17.5 39A16 16 0 0 0 47 36.5', '{b}', 5) + plein('M50 14.5v12a1.5 1.5 0 0 1-1.5 1.5h-12zM14 49.5v-12a1.5 1.5 0 0 1 1.5-1.5h12z'),
    'bluetooth': trait('M21 23l22 18-11 9V14l11 9-22 18', '{b}', 4.5),
    'son': plein('M13 27a3 3 0 0 1 3-3h6l9.5-8a1.5 1.5 0 0 1 2.5 1.1v29.8a1.5 1.5 0 0 1-2.5 1.1L22 40h-6a3 3 0 0 1-3-3z') + trait('M40 25.5a9 9 0 0 1 0 13', '{b}', 4) + trait('M45.5 19.5a17 17 0 0 1 0 25', '{d}', 4),
    'horloge': rond(32, 32, 18) + trait('M32 21.5V32l7 5', e=4),
    'user': rond(32, 24, 9) + plein('M14 48.5C14 32 50 32 50 48.5a2 2 0 0 1-2 2H16a2 2 0 0 1-2-2z'),
    'soleil': rond(32, 32, 9.5) + RAYONS,
    'lune': plein('M47.5 37.5A18 18 0 0 1 26.5 16.5a1.2 1.2 0 0 0-1.7-1.3 18.5 18.5 0 1 0 24 24 1.2 1.2 0 0 0-1.3-1.7z'),
    'clavier': bloc(11, 19, 42, 26, 6) + ''.join(bloc(x, 25, 4, 4, 1.2, '{c}') for x in (17, 25, 33, 41)) + bloc(17, 34, 4, 4, 1.2, '{c}') + bloc(25, 34, 20, 4, 1.2, '{c}'),
    'souris': bloc(20, 12, 24, 40, 12) + trait('M32 20v7', e=4),
    'ecran': bloc(12, 15, 40, 27, 5) + bloc(17, 20, 30, 17, 2, '{c}') + trait('M32 42v6M24 50h16', '{b}', 4),
    'cloche': plein('M32 12a13 13 0 0 1 13 13v8l4 6.5a2 2 0 0 1-1.7 3H16.7a2 2 0 0 1-1.7-3L19 33v-8a13 13 0 0 1 13-13z') + plein('M26 46h12a6 6 0 0 1-12 0z', '{d}'),
    'drapeau': plein('M20 15h26a1.5 1.5 0 0 1 1.2 2.4L41 25l6.2 7.6A1.5 1.5 0 0 1 46 35H20z') + trait('M19 14v37', '{b}', 4.5),
    'batterie': bloc(11, 21, 38, 22, 6) + bloc(51, 28, 4, 8, 2) + bloc(16, 26, 18, 12, 3, '{c}'),
    'terminal': bloc(12, 15, 40, 34, 6) + trait('M20 26l6 6-6 6M31 38h12', e=4),
    'telephone': bloc(19, 11, 26, 42, 6) + bloc(23, 17, 18, 26, 2, '{c}') + rond(32, 48, 2, '{c}'),
    'bouclier': plein('M32 12l16 6v12c0 11-6.5 18-16 22-9.5-4-16-11-16-22V18z') + trait('M24.5 31.5l5.5 5.5 10-10.5', e=4.5),
    'retour': trait('M19 19v11h11', '{b}', 5) + trait('M20 29.5A15.5 15.5 0 1 1 18 40', '{b}', 5) + trait('M33 27v8l5 3', '{d}', 4),
    'usb': bloc(24, 11, 16, 13, 2.5, '{d}') + bloc(19, 22, 26, 31, 6) + trait('M27 37h10M32 32v10', e=4),
    'archive': bloc(12, 15, 40, 12, 4) + plein('M15 30h34v14a5 5 0 0 1-5 5H20a5 5 0 0 1-5-5z', '{d}') + bloc(26, 34, 12, 5, 2.5),
    'capture': trait('M15 24v-5a4 4 0 0 1 4-4h5M40 15h5a4 4 0 0 1 4 4v5M49 40v5a4 4 0 0 1-4 4h-5M24 49h-5a4 4 0 0 1-4-4v-5', '{b}', 4) + rond(32, 32, 8.5),
    'lecteur': plein(FEUILLE) + plein('M36 13l10 10h-7a3 3 0 0 1-3-3z', '{c}') + trait('M23 32h16M23 39h16M23 46h9', e=3),
    'activite': bloc(12, 14, 40, 36, 6) + trait('M18 33h6l4-9 7 17 4-8h7', e=3.5),
    'loupe': '<circle cx="29" cy="29" r="12.5" fill="none" stroke="{b}" stroke-width="5"/>' + trait('M39 39l9.5 9.5', '{b}', 6),
    'bulle': plein('M32 14c11 0 19 6.5 19 15.5S43 45 32 45c-1.8 0-3.5-.2-5.2-.5L18 49a1 1 0 0 1-1.4-1.2l1.6-6.4C14.8 38.5 13 34.3 13 29.5 13 20.5 21 14 32 14z') + trait('M23 26.5h18M23 33h11', e=3.6),
    # L'arrêt
    'marche': trait('M32 13v17', '{b}', 5) + trait('M22 20.5a16 16 0 1 0 20 0', '{b}', 5),
    'cadenas': trait('M23 30v-6a9 9 0 0 1 18 0v6', '{d}', 5) + bloc(16, 28, 32, 23, 6) + rond(32, 39.5, 3.5, '{c}'),
    'sortie': plein('M18 13h14a4 4 0 0 1 4 4v30a4 4 0 0 1-4 4H18a4 4 0 0 1-4-4V17a4 4 0 0 1 4-4z', '{d}') + trait('M27 32h22M41.5 23.5L50 32l-8.5 8.5', '{b}', 5),
}

# Les signes blancs posés sur nos dossiers, repris des formes ci-dessus
SIGNES = {'': None, '-documents': 'lecteur', '-pictures': 'photo', '-music': 'note', '-videos': 'video', '-download': 'fleche', '-desktop': 'ecran', '-home': 'maison'}
FORMES['fleche'] = trait('M32 14v26M20 30l12 12 12-12', '{b}', 6)
FORMES['maison'] = plein('M30 13.7a3 3 0 0 1 4 0l17 15a2 2 0 0 1-1.3 3.5H47V46a4 4 0 0 1-4 4h-6V38H27v12h-6a4 4 0 0 1-4-4V32.2h-2.7a2 2 0 0 1-1.3-3.5z')


def melange(a, b, p):
    """La couleur a, avec une part p de b."""
    return '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - p) + int(b[i:i + 2], 16) * p):02X}' for i in (1, 3, 5))


def eclaire(c, p=0.12):
    """La même couleur, plus claire et plus vive : le mélange avec du blanc la ternirait."""
    h, l, s = colorsys.rgb_to_hls(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    return '#' + ''.join(f'{round(v * 255):02X}' for v in colorsys.hls_to_rgb(h, min(1, l + p), min(1, s * 1.12)))


def forme(nom, coupe, blanc='#FFFFFF'):
    """Le dessin seul, dans la grille de 64 ; coupe : la couleur vue à travers ses découpes."""
    return FORMES[nom].replace('{b}', blanc).replace('{d}', melange(coupe, blanc, 0.62)).replace('{c}', coupe)


def icone(nom, fond, taille=64, rayon=0.26, blanc='#FFFFFF'):
    """Une icône entière : la forme sur un carré aux coins doux, éclairé par le haut."""
    clair, b = eclaire(fond), 2 if rayon else 0
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{taille}" height="{taille}" viewBox="0 0 64 64">'
            f'<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{clair}"/><stop offset="1" stop-color="{fond}"/></linearGradient>'
            f'<rect x="{b}" y="{b}" width="{64 - 2 * b}" height="{64 - 2 * b}" rx="{60 * rayon:g}" fill="url(#f)"/>'
            f'<g transform="translate(1.3 1.3) scale(.96)">{forme(nom, melange(fond, clair, 0.4), blanc)}</g></svg>')


def seule(nom, taille, coupe, blanc='#FFFFFF'):
    """La forme sans son carré, pour une tuile déjà colorée."""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{taille}" height="{taille}" viewBox="10 10 44 44">{forme(nom, coupe, blanc)}</svg>'


def dossier(signe=None, base='#14A58E'):
    """Un dossier : le fond, le papier qui dépasse, le devant éclairé, et son signe."""
    clair, sombre = eclaire(base, 0.16), melange(base, '#000000', 0.22)
    marque = f'<g transform="translate(19 25.5) scale(.42)" opacity=".95">{forme(signe, base)}</g>' if signe else ''
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            f'<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{clair}"/><stop offset="1" stop-color="{base}"/></linearGradient>'
            f'<path d="M4 17a6 6 0 0 1 6-6h13.5a6 6 0 0 1 4.3 1.8L31.5 17H54a6 6 0 0 1 6 6v24H4z" fill="{sombre}"/>'
            '<rect x="9" y="20" width="46" height="20" rx="3" fill="#FFFFFF" opacity=".85"/>'
            f'<rect x="4" y="24" width="56" height="31" rx="6.5" fill="url(#f)"/>{marque}</svg>')
