"""Dessine les icônes de nos logiciels, des réglages, des dossiers et de la barre, pour nos deux thèmes d'icônes.
python3 icones.py THEME_CLAIR THEME_SOMBRE
Trois familles (familles.py) : ces deux thèmes pour pix ; à côté, Pixel-OS-Windows et Pixel-OS-Mac, qui héritent du reste.
Pour chaque thème, THEME-dossiers-COULEUR n'a que les dossiers d'une autre couleur, et hérite du reste."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import familles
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

# Une seule couleur par nom, assez soutenue pour que les signes blancs se lisent.
TEINTES = {'turquoise': '#14A58E', 'bleu': '#2F7FD6', 'violet': '#8457C6', 'rose': '#D8508F', 'rouge': '#D34A4F', 'orange': '#E07B1F', 'jaune': '#E3A414', 'vert': '#45A049', 'gris': '#6E7F91', 'noir': '#3A4552'}


def dossiers(famille, theme, base):
    for signe, noms in DOSSIERS:
        for nom in noms.split(): pose(f'{theme}/places/{nom}.svg', familles.dossier(famille, signe, base))


def index(theme, nom, herite, *ranges):
    os.makedirs(theme, exist_ok=True)
    pose(f'{theme}/index.theme', f'[Icon Theme]\nName=Pixel OS ({nom})\nHidden=true\nInherits={os.path.basename(herite)},hicolor\nDirectories={",".join(ranges)}\n\n'
         + '\n\n'.join(f'[{r}]\nSize=64\nMinSize=16\nMaxSize=512\nType=Scalable\nContext={dict(apps="Applications", places="Places")[r]}' for r in ranges))


def pose(chemin, dessin):
    if os.path.islink(chemin): os.unlink(chemin)  # sinon on écrirait dans l'icône de Papirus
    with open(chemin, 'w', encoding='utf-8') as f: f.write(dessin + '\n')


# Le fond presque noir de Plume, de la calculatrice et du terminal s'éclaircit pour une barre sombre.
for principal, encre, noir in zip(sys.argv[1:] if __name__ == '__main__' else (), ('#2A323C', '#E9EDF1'), (ENCRE, '#4A5764')):
    for famille, suite in (('pix', ''), ('windows', '-Windows'), ('mac', '-Mac')):
        theme = f'{os.path.dirname(principal)}/{os.path.basename(principal).replace("Pixel-OS", "Pixel-OS" + suite)}'
        if suite: index(theme, famille, principal, 'apps', 'places')
        os.makedirs(f'{theme}/apps', exist_ok=True)
        for trait, fond, noms in [(LOGICIELS[i][1], LOGICIELS[i][2], noms) for i, noms in NOMS.items()] + AUTRES:
            for nom in noms.split(): pose(f'{theme}/apps/{nom}.svg', familles.icone(famille, trait, noir if fond == ENCRE else fond))
        for nom, pleine in (('user-trash', False), ('user-trash-full', True)): pose(f'{theme}/apps/{nom}.svg', familles.corbeille(famille, pleine))
        for couleur, base in TEINTES.items():
            origine = couleur == familles.ORIGINE[famille]
            autre = theme if origine else f'{theme}-dossiers-{couleur}'
            os.makedirs(f'{autre}/places', exist_ok=True)
            dossiers(famille, autre, None if origine else base)
            if not origine: index(autre, f'dossiers : {couleur}', theme, 'places')
    for nom, trait in BARRE.items(): pose(f'{principal}/apps/pixel-os-{nom}.svg', svg(trait, 24, encre))
