"""Dessine les icônes de nos logiciels, des réglages, des dossiers et de la barre, pour nos deux thèmes d'icônes.
python3 icones.py THEME_CLAIR THEME_SOMBRE"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formes
from formes import BLEU, CIEL, ENCRE, GRIS, ORANGE, ROSE, ROUGE, VERT, VIOLET
from logiciels import LOGICIELS, svg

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

# Les réglages et l'arrêt : (forme, couleur, noms demandés)
AUTRES = [
    ('fenetres', BLEU, 'preferences-desktop-theme org.xfce.xfwm4 org.xfce.xfwm4-tweaks org.xfce.workspaces preferences-system-windows'),
    ('soleil', ORANGE, 'weather-clear brightnesssettings redshift'), ('lune', VIOLET, 'weather-clear-night system-suspend system-suspend-hibernate'),
    ('gouttes', ROSE, 'applications-graphics kvantum libreoffice-draw'), ('photo', CIEL, 'preferences-desktop-wallpaper'),
    ('eclair', VERT, 'preferences-system-power preferences-system-power-management'), ('oeil', BLEU, 'preferences-desktop-accessibility'),
    ('cle', GRIS, 'applications-utilities'), ('plus', VERT, 'system-software-install'), ('boucle', VERT, 'system-software-update'),
    ('bluetooth', BLEU, 'blueman blueman-device'), ('son', ROSE, 'multimedia-volume-control'), ('horloge', ORANGE, 'preferences-system-time'),
    ('user', CIEL, 'system-users'), ('clavier', GRIS, 'preferences-desktop-keyboard onboard'), ('souris', GRIS, 'preferences-desktop-peripherals'),
    ('ecran', CIEL, 'preferences-desktop-display'), ('cloche', ROUGE, 'preferences-desktop-notification'), ('drapeau', ROUGE, 'preferences-desktop-locale'),
    ('demi', ENCRE, 'preferences-system-session-services'), ('lecteur', CIEL, 'preferences-desktop-filetype-association'), ('terminal', ENCRE, 'utilities-terminal'),
    ('telephone', BLEU, 'kdeconnect'), ('bouclier', VERT, 'org.gnome.DejaDup'), ('retour', ORANGE, 'timeshift'), ('usb', CIEL, 'org.kde.isoimagewriter'),
    ('archive', ORANGE, 'lxqt-archiver'), ('capture', VIOLET, 'screengrab'), ('lecteur', ROUGE, 'qpdfview'), ('activite', VERT, 'qps'),
    ('loupe', CIEL, 'zoom-in zoom-best-fit magnus'), ('bulle', VIOLET, 'orca'), ('impr', GRIS, 'printer'), ('scan', CIEL, 'scanner'),
    ('marche', ROUGE, 'system-shutdown'), ('boucle', ORANGE, 'system-reboot'), ('cadenas', GRIS, 'system-lock-screen'), ('sortie', CIEL, 'system-log-out'),
    ('calc', GRIS, 'libreoffice-math'),
]
# Les dossiers : (signe, noms demandés)
DOSSIERS = [
    (None, 'folder inode-directory folder-open'), ('maison', 'user-home folder-home'), ('ecran', 'user-desktop folder-desktop'), ('lecteur', 'folder-documents'),
    ('photo', 'folder-pictures folder-images'), ('note', 'folder-music'), ('video', 'folder-videos folder-video'), ('fleche', 'folder-download folder-downloads'),
]

# Le fond presque noir de Plume, de la calculatrice et du terminal s'éclaircit pour une barre sombre.
for theme, encre, noir in zip(sys.argv[1:], ('#2A323C', '#E9EDF1'), (ENCRE, '#4A5764')):
    def pose(chemin, dessin):
        chemin = f'{theme}/{chemin}.svg'
        if os.path.islink(chemin): os.unlink(chemin)  # sinon on écrirait dans l'icône de Papirus
        with open(chemin, 'w', encoding='utf-8') as f: f.write(dessin + '\n')
    for trait, fond, noms in [(LOGICIELS[i][1], LOGICIELS[i][2], noms) for i, noms in NOMS.items()] + AUTRES:
        for nom in noms.split(): pose(f'apps/{nom}', formes.icone(trait, noir if fond == ENCRE else fond))
    for signe, noms in DOSSIERS:
        for nom in noms.split(): pose(f'places/{nom}', formes.dossier(signe))
    for nom, trait in BARRE.items(): pose(f'apps/pixel-os-{nom}', svg(trait, 24, encre))
