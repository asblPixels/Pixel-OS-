"""Dessine les icônes de nos logiciels et de la barre, pour nos deux thèmes d'icônes.
python3 icones.py THEME_CLAIR THEME_SOMBRE"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logiciels import ENCRE, LOGICIELS, svg

# Les noms sous lesquels le bureau, les menus et les fenêtres demandent chaque icône
NOMS = {
    'internet': 'brave-browser brave', 'courriel': 'thunderbird thunderbird-esr', 'fichiers': 'system-file-manager pcmanfm-qt',
    'plume': 'plume', 'photos': 'lximage-qt', 'musique': 'elisa', 'videos': 'vlc', 'eid': 'eid-viewer',
    'tableur': 'libreoffice-calc', 'presentation': 'libreoffice-impress', 'imprimante': 'system-config-printer',
    'scanner': 'simple-scan org.gnome.SimpleScan', 'camera': 'cheese org.gnome.Cheese', 'calculatrice': 'accessories-calculator kcalc org.kde.kcalc',
    'logitheque': 'plasmadiscover org.kde.discover', 'aide': 'help-browser', 'reglages': 'preferences-system preferences-desktop lxqt-config',
}
# Les boutons de la barre : la recherche, et le panneau rapide propre à chaque apparence
BARRE = {'loupe': 'loupe', 'panneau-bulle': 'bulle', 'panneau-curseurs': 'curseurs'}

# Le fond presque noir de Plume et de la calculatrice s'éclaircit pour une barre sombre.
for theme, encre, noir in zip(sys.argv[1:], ('#2A323C', '#E9EDF1'), (ENCRE, '#53616F')):
    def pose(nom, dessin):
        chemin = f'{theme}/apps/{nom}.svg'
        if os.path.islink(chemin): os.unlink(chemin)  # sinon on écrirait dans l'icône de Papirus
        with open(chemin, 'w', encoding='utf-8') as f: f.write(dessin + '\n')
    for i, noms in NOMS.items():
        _, trait, fond, *_ = LOGICIELS[i]
        for nom in noms.split(): pose(nom, svg(trait, 64, fond=noir if fond == ENCRE else fond, rayon=0.26))
    for nom, trait in BARRE.items(): pose(f'pixel-os-{nom}', svg(trait, 24, encre))
