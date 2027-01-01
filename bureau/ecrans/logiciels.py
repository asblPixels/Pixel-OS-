"""Les logiciels de Pixel OS : nom, couleur, dessin et lanceur. Un seul endroit pour tous les menus."""
from commun import NOUS, GdkPixbuf, Gio, GLib, Gtk
import formes
from formes import BLEU, CIEL, ENCRE, GRIS, ORANGE, ROSE, ROUGE, VERT, VIOLET

TRAITS = {
    'dossier': 'M4 7h6l1.5 2H20v10H4z',
    'globe': 'M12 19.5a7.5 7.5 0 1 0 0-15 7.5 7.5 0 0 0 0 15M4.5 12h15M12 4.5c3 3 3 12 0 15M12 4.5c-3 3-3 12 0 15',
    'mail': 'M4.5 6.5h15v11h-15zM4.5 7l7.5 6 7.5-6',
    'plume': 'M6 19c1-7 5-12 13-14-1 7-4 11-10 11M6 19l7-8',
    'grille': 'M5 5h14v14H5zM5 10h14M5 14.5h14M10 5v14',
    'diapo': 'M4.5 5h15v10h-15zM12 15v4M8.5 19h7M8 11l3-2.5 2 1.5 3-3',
    'photo': 'M4.5 5.5h15v13h-15zM5 16l4.5-4.5 4 4 2-2 4 4M15.5 9.5v.1',
    'note': 'M9 17V6l9-2v11M9 17a2.5 2 0 1 1-5 0 2.5 2 0 0 1 5 0M18 15a2.5 2 0 1 1-5 0 2.5 2 0 0 1 5 0',
    'video': 'M4.5 6.5h10v11h-10zM14.5 10.5l5-3v9l-5-3',
    'sac': 'M5 8h14l-1 11.5H6zM9 8a3 3 0 0 1 6 0M12 11v5M9.5 13.5h5',
    'roue': 'M12 15.2a3.2 3.2 0 1 0 0-6.4 3.2 3.2 0 0 0 0 6.4M12 3.5v2.5M12 18v2.5M3.5 12H6M18 12h2.5M6 6l1.8 1.8M16.2 16.2L18 18M6 18l1.8-1.8M16.2 7.8L18 6',
    'carte': 'M4 6h16v12H4zM7 14.5c.5-2 4.5-2 5 0M9.5 11.5v-.1M15 10h2.5M15 13.5h2.5',
    'calc': 'M6 4h12v16H6zM9 7.5h6M9 12v.1M12 12v.1M15 12v.1M9 16v.1M12 16v.1M15 16v.1',
    'impr': 'M7 9V4h10v5M5 9h14v8H5zM8 14h8v6H8z',
    'scan': 'M4.5 9V5H9M15 5h4.5v4M19.5 15v4H15M9 19H4.5v-4M4 12h16',
    'aide': 'M9 9.5a3 3 0 1 1 4.5 2.5c-1 .6-1.5 1.2-1.5 2.5M12 18v.1',
    'cam': 'M4.5 8h4l1.5-2h4l1.5 2h4v10.5h-15zM12 16a3 3 0 1 0 0-6 3 3 0 0 0 0 6',
    'doc': 'M7 4h7l4 4v12H7zM14 4v4h4',
    'user': 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8M4.5 20c.8-7 14.2-7 15 0',
    'marche': 'M12 3v9M7 6.5a7.5 7.5 0 1 0 10 0',
    'lune': 'M19 14.5A8 8 0 0 1 9.5 5a8 8 0 1 0 9.5 9.5',
    'boucle': 'M19 12a7 7 0 1 1-2-5M17 3v4h-4',
    'cadenas': 'M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3',
    'sortie': 'M10 4H5v16h5M10 12h10M16 8l4 4-4 4',
    'wifi': 'M3 9.5a13 13 0 0 1 18 0M6 13a8.5 8.5 0 0 1 12 0M9 16.4a4.2 4.2 0 0 1 6 0M12 19.6v.1',
    'bluetooth': 'M7 8l10 8-5 4V4l5 4-10 8',
    'avion': 'M12 3v18M12 9l9 5M12 9l-9 5M8.5 21h7',
    'loupe': 'M10.5 17a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13M15.5 15.5L21 21',
    'pinceau': 'M20 4L10 14M10 13c-3-1-5 1-5 4 0 1-1 2-2 2 4 2 9 1 9-4z',
    'soleil': 'M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6L7 7M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4',
    'son': 'M4 9.5v5h3.5L12 19V5L7.5 9.5zM15.5 9a4.5 4.5 0 0 1 0 6',
    'batterie': 'M3 8h16v8H3zM21 11v2M6 11v2M9 11v2',
    'cases': 'M5 5h5v5H5zM14 5h5v5h-5zM5 14h5v5H5zM14 14h5v5h-5z',
    'bulle': 'M4.5 5h15v11.5h-6L10 20v-3.5H4.5z',
    'curseurs': 'M7.2 4.5h9.6a3 3 0 0 1 0 6H7.2a3 3 0 0 1 0-6M7.2 13.5h9.6a3 3 0 0 1 0 6H7.2a3 3 0 0 1 0-6M7.4 7.5v.1M16.6 16.5v.1',
    'fleche': 'M4 12h14M13 6l6 6-6 6',
    'capture': 'M4 8.5V4h4.5M15.5 4H20v4.5M20 15.5V20h-4.5M8.5 20H4v-4.5M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6',
    'ecran': 'M3.5 5h17v11.5h-17zM12 16.5V20M8.5 20h7',
    'zone': 'M4 8V4h4M16 4h4v4M20 16v4h-4M8 20H4v-4M11 4h2M11 20h2M4 11v2M20 11v2',
    'texte': 'M5 7.5V5h14v2.5M12 5v14M9 19h6',
    'rond': 'M12 12v.1',
}
# identifiant : (nom, dessin, couleur, lanceur posé par bureau/installer.sh, mots qui aident à le trouver)
LOGICIELS = {
    'internet': ('Internet', 'globe', BLEU, 'menu/internet', 'web site brave google navigateur'),
    'courriel': ('Courriel', 'mail', CIEL, 'menu/courriel', 'mail email message lettre thunderbird'),
    'fichiers': ('Fichiers', 'dossier', VERT, 'menu/fichiers', 'dossier document explorateur finder clé usb'),
    'plume': ('Plume', 'plume', ENCRE, 'menu/plume', 'écrire lettre word texte pdf document'),
    'photos': ('Photos', 'photo', ORANGE, 'menu/photos', 'image'),
    'musique': ('Musique', 'note', VIOLET, 'menu/musique', 'chanson son vlc'),
    'videos': ('Vidéos', 'video', ROUGE, 'menu/videos', 'film vlc'),
    'eid': ('Carte d’identité', 'carte', ROUGE, 'applications/eid-viewer', 'eid impôts commune démarche tax-on-web itsme'),
    'tableur': ('Tableur', 'grille', VERT, 'menu/tableur', 'excel budget calcul'),
    'presentation': ('Présentations', 'diapo', ORANGE, 'menu/presentation', 'powerpoint diapo'),
    'imprimante': ('Imprimantes', 'impr', GRIS, 'menu/imprimante', 'imprimer papier'),
    'scanner': ('Numériser', 'scan', CIEL, 'menu/scanner', 'scanner copie'),
    'camera': ('Appareil photo', 'cam', ROSE, 'menu/camera', 'webcam'),
    'capture': ('Capturer l’écran', 'capture', VIOLET, 'menu/capture', 'impression capture copie image film filmer texte screenshot'),
    'calculatrice': ('Calculatrice', 'calc', ENCRE, 'menu/calculatrice', 'compter'),
    'logitheque': ('Logithèque', 'sac', VERT, 'menu/logitheque', 'installer logiciel application store magasin'),
    'aide': ('Aide', 'aide', BLEU, 'menu/aide', 'contact pixel’s secours'),
    'reglages': ('Réglages', 'roue', GRIS, 'barre/reglages', 'paramètres configuration préférences'),
}


def present(i):
    """Le logiciel est-il installé ? Un lanceur dont le programme manque ne se charge pas (TryExec)."""
    try: return Gio.DesktopAppInfo.new_from_filename(f'{NOUS}/{LOGICIELS[i][3]}.desktop') is not None
    except TypeError: return False


def presents(): return [i for i in LOGICIELS if present(i)]


def ouvre(i): ouvre_info(Gio.DesktopAppInfo.new_from_filename(f'{NOUS}/{LOGICIELS[i][3]}.desktop'))


def ouvre_info(info):
    try: info.launch([], None)
    except GLib.Error as e: print(f'{info.get_name()} : {e.message}', flush=True)


def tous():
    """Toutes les applications du menu, dans l'ordre alphabétique : (nom, Gio.AppInfo)."""
    return sorted(((a.get_display_name(), a) for a in Gio.AppInfo.get_all() if a.should_show()), key=lambda x: GLib.utf8_collate_key(x[0].casefold(), -1))


def svg(trait, taille, couleur='#FFFFFF', fond=None, rayon=0.0, epais=1.7):
    if fond and trait in formes.FORMES: return formes.icone(trait, fond, taille, rayon, couleur)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{taille}" height="{taille}" viewBox="0 0 24 24">'
            f'<path d="{TRAITS[trait]}" fill="none" stroke="{couleur}" stroke-width="{epais}" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def vecteur(texte):
    flux = Gio.MemoryInputStream.new_from_bytes(GLib.Bytes.new(texte.encode()))
    return Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_stream(flux, None))


def dessin(*trait, **forme):
    """Avec un fond : une icône pleine, dont le rayon va de 0 (carrée) à 0.5 (ronde). Sans fond : un signe au trait, pour les boutons."""
    return vecteur(svg(*trait, **forme))


def signe(i, taille, couleur):
    """La forme d'un logiciel, seule, sur une tuile de cette couleur."""
    return vecteur(formes.seule(LOGICIELS[i][1], taille, couleur))


def icone(i, taille, rayon=0.26):
    """L'icône d'un de nos logiciels."""
    return dessin(LOGICIELS[i][1], taille, fond=LOGICIELS[i][2], rayon=rayon)
