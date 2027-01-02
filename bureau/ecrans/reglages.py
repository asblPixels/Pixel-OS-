"""Les Réglages, rangés et nommés comme dans le système que la personne connaît : façon Windows 10, Windows 11, Mac, ou Pixel OS.

Les réglages sont les mêmes partout (RANGS) ; seuls le plan (PLANS), les mots (MOTS) et la forme changent.
Un réglage que ce PC n'a pas, ou dont le programme manque, ne s'affiche pas."""
import os, re, shutil, socket, threading
import appareils, centre, familles, infos, maj
from centre import Regle, commande, lance
from commun import CONFIG, COULEURS, FORMES, NOUS, PIXSTYLE, Ecran, Gdk, GdkPixbuf, Gio, GLib, Gtk, apparence, boite, classe, couleur, famille, habillage, image, joue, lit, sombre, texte
from formes import BLEU, CIEL, ENCRE, GRIS, ORANGE, ROSE, ROUGE, VERT, VIOLET
from icones import TEINTES
from logiciels import dessin, vecteur
from accueil import simple

CSS = '''
.reg {{ background-color: {creux}; }}
.reg .page {{ background-color: {page}; }}
.reg .cote {{ background-color: {cote}; }}
.reg scrolledwindow, .reg viewport {{ background: none; border: none; }}
.reg label.grand {{ font-size: {t_grand}px; font-weight: 600; }}
.reg label.groupe {{ font-size: 15px; font-weight: 600; }}
.reg .carte {{ background-color: {carte}; border: 1px solid {bord}; border-radius: {rond}px; }}
.reg .rang {{ padding: 11px 16px; min-height: 34px; }}
.reg .trait {{ background-color: {bord}; min-height: 1px; }}
.reg button.rang, .reg button.nav, .reg button.cat, .reg button.tuile {{ background-color: transparent; border: 1px solid transparent; box-shadow: none; }}
.reg button.rang {{ border-radius: {rond}px; }}
.reg button.rang.carte {{ background-color: {carte}; border-color: {bord}; }}
.reg button.rang.carte:hover, .reg button.rang:hover, .reg button.cat:hover, .reg button.nav:hover {{ background-color: {survol}; border-color: transparent; }}
.reg button.nav {{ border-radius: {rond_nav}px; padding: {pad_nav}; min-height: 26px; }}
.reg button.nav.ici {{ background-color: {nav_ici}; }}
.reg button.nav.ici label {{ color: {nav_encre}; font-weight: 600; }}
.reg button.nav .repere {{ background-color: transparent; border-radius: 2px; min-width: 4px; min-height: 18px; }}
.reg button.nav.ici .repere {{ background-color: {fort}; }}
.reg button.cat {{ border-radius: {rond}px; padding: 14px; }}
.reg button.tuile {{ border: 3px solid transparent; border-radius: {rond_t}px; padding: 4px; }}
.reg button.tuile:hover {{ border-color: {trait}; }}
.reg button.tuile.ici {{ border-color: {fort}; }}
.reg button.pastille {{ border-radius: {pastille}px; border: 3px solid {carte}; padding: 0; min-width: 30px; min-height: 30px; }}
.reg button.pastille.ici {{ border-color: {encre}; }}
{pastilles}
.reg switch {{ background-image: none; background-color: {trait}; border: 1px solid {doux}; border-radius: 14px; min-height: 24px; min-width: 48px; box-shadow: none; }}
.reg switch:checked {{ background-color: {plein_survol}; border-color: {plein_survol}; }}
.reg switch slider {{ background-image: none; background-color: #FFFFFF; border: 1px solid {doux}; border-radius: 11px; min-width: 18px; min-height: 18px; margin: 2px; box-shadow: none; }}
.reg switch image {{ color: transparent; }}
.reg scale {{ padding: 0; min-width: 210px; min-height: 28px; }}
.reg scale trough {{ background-image: none; background-color: {trait}; border: 0; border-radius: 3px; min-height: 6px; }}
.reg scale highlight {{ background-image: none; background-color: {fort}; border: 0; border-radius: 3px; min-height: 6px; }}
.reg scale slider {{ background-image: none; background-color: {fort}; border: 0; box-shadow: none; border-radius: 10px; min-width: 20px; min-height: 20px; margin: -7px 0; }}
.reg progressbar trough {{ background-image: none; background-color: {trait}; border: 0; border-radius: {rond_b}px; min-height: 12px; }}
.reg progressbar progress {{ background-image: none; background-color: {fort}; border: 0; border-radius: {rond_b}px; min-height: 12px; }}
.reg entry {{ min-height: 22px; font-size: 15px; border: 1px solid {doux}; }}
.reg scrollbar, .reg scrollbar trough {{ background: none; border: none; }}
.reg scrollbar slider {{ background-color: {trait}; border: none; border-radius: 6px; min-width: 7px; min-height: 40px; }}
'''


def au_calme(travail, suite=lambda _: None):
    threading.Thread(target=lambda: GLib.idle_add(lambda r: suite(r) and False, travail()), daemon=True).start()


def vue(nom): return lambda oui: lance('pixel-os', 'vue', nom, 'oui' if oui else 'non')
def pix(etape): return ('pixel-os-bienvenue', '--etape', etape)


DOCK = ('net.launchpad.plank.dock.settings', '/net/launchpad/plank/docks/dock1/')
def grossit(oui=None):
    """Les icônes du dock qui grossissent sous la souris. Sans dock dans cet habillage, rien à régler."""
    if Gio.SettingsSchemaSource.get_default().lookup(DOCK[0], True) is None or habillage() in ('windows', 'windows11', 'prisme'): return None
    d = Gio.Settings.new_with_path(*DOCK)
    if oui is None: return d.get_boolean('zoom-enabled')
    d.set_boolean('zoom-enabled', oui); d.sync()
def sonne_ou_non(oui):
    GLib.file_set_contents(f'{CONFIG}/sons', b'oui' if oui else b'non')
    if oui: joue('ouverture')


def eclaire(v): lance('pkexec', '/usr/bin/lxqt-backlight_backend', str(v), '%', limite=5)
def sonne(v):
    commande('wpctl', 'set-volume', '-l', '1.0', centre.SINK, f'{v}%')
    commande('wpctl', 'set-mute', centre.SINK, '0' if v else '1')


HEURE = ('org.freedesktop.timedate1', '/org/freedesktop/timedate1')
def heure_auto():
    try:
        r = Gio.bus_get_sync(Gio.BusType.SYSTEM).call_sync(*HEURE, 'org.freedesktop.DBus.Properties', 'GetAll', GLib.Variant('(s)', (HEURE[0],)), None, Gio.DBusCallFlags.NONE, 1500, None).unpack()[0]
        return r['NTP'] if r['CanNTP'] else None
    except (GLib.Error, KeyError): return None
def regle_heure(oui):
    try: Gio.bus_get_sync(Gio.BusType.SYSTEM).call_sync(*HEURE, HEURE[0], 'SetNTP', GLib.Variant('(bb)', (oui, True)), None, Gio.DBusCallFlags.NONE, 20000, None)
    except GLib.Error as e: print(f'Heure : {e.message}', flush=True)


def etat():
    """Ce que ce PC possède, et comment il est réglé. None : il ne l'a pas."""
    e = centre.etat()
    e['heure_auto'] = heure_auto()
    e['clavier_ecran'], e['voix'] = centre.tourne('onboard'), centre.tourne('orca')
    e['outils'] = os.path.lexists(f'{GLib.get_user_data_dir()}/applications/qterminal.desktop')
    e['sons'] = lit(f'{CONFIG}/sons') != 'non' if habillage() in PIXSTYLE else None
    e['grossit'] = grossit()
    e['modes'] = [m for m in ('power-saver', 'balanced', 'performance') if f'{m}:' in (commande('powerprofilesctl', 'list') or '')]
    e['mode'] = (commande('powerprofilesctl', 'get') or '').strip()
    e['sorties'], e['micros'], e['ecrans'] = appareils.sons('Sinks'), appareils.sons('Sources'), appareils.ecrans()
    return e


def taille(o): return f'{o / 1e9:.0f} Go' if o < 1e12 else f'{o / 1e12:.1f} To'.replace('.', ',')
def disque():
    d = shutil.disk_usage(os.path.expanduser('~'))
    return d.used / d.total, f'{taille(d.free)} libres sur {taille(d.total)}'
def processeur():
    return next((re.sub(r'\((R|TM)\)| CPU| Processor', '', l.split(':', 1)[1]).strip() for l in lit('/proc/cpuinfo').split('\n') if l.startswith('model name')), 'Inconnu')
def memoire(): return f'{round(int(lit("/proc/meminfo").split()[1]) / 1048576 + 0.4)} Go'


# Chaque réglage : (nom, explication, dessin, couleur, sorte, ce qu'il fait)
#   fiche : une valeur lue par infos.py ; vers : ouvre un programme ; bascule et curseur : (clé de l'état, action) ; info : une valeur ; geste : une action ; special : une pièce de Page
RANGS = {
    'lumiere': ('Luminosité', '', 'soleil', ORANGE, 'curseur', ('lumiere', eclaire, 5)),
    'douce': ('Lumière douce', 'Des couleurs plus chaudes le soir', 'lune', VIOLET, 'bascule', ('douce', vue('redshift'))),
    'resolution': ('Résolution', 'Plus elle est petite, plus tout paraît grand', 'ecran', CIEL, 'special', 'resolution'),
    'second': ('Second écran', 'Une télévision ou un projecteur, par exemple', 'ecran', CIEL, 'special', 'second'),
    'volume': ('Volume', '', 'son', ROSE, 'curseur', ('son', sonne, 0)),
    'sortie': ('Où sort le son', 'Haut-parleurs, casque ou télévision', 'son', ROSE, 'special', 'sortie'),
    'micro': ('Micro', 'Celui des appels et des vidéos', 'son', VIOLET, 'special', 'micro'),
    'avis_place': ('Place des messages', 'Le coin de l’écran où ils apparaissent', 'cloche', ROUGE, 'special', 'avis_place'),
    'avis_duree': ('Durée des messages', 'Ceux qui demandent une réponse restent jusqu’au clic', 'horloge', ROUGE, 'special', 'avis_duree'),
    'mode': ('Mode d’alimentation', 'Économie fait durer la batterie, Rapide donne toute la puissance', 'eclair', VERT, 'special', 'modes'),
    'veille': ('Écran et mise en veille', 'Quand éteindre l’écran ou endormir le PC', 'lune', VIOLET, 'vers', ('lxqt-config-powermanagement',)),
    'disque': ('Disque local', '', 'archive', GRIS, 'special', 'disque'),
    'nom': ('Nom de l’appareil', '', 'ecran', CIEL, 'info', socket.gethostname),
    'processeur': ('Processeur', '', 'activite', GRIS, 'info', processeur),
    'memoire': ('Mémoire (RAM)', '', 'fenetres', BLEU, 'info', memoire),
    'version': ('Pixel OS', '', 'plus', VERT, 'info', lambda: f'Version {lit("/opt/pixel-os/version", "inconnue")}'),
    'bluetooth': ('Bluetooth', '', 'bluetooth', BLEU, 'bascule', ('bluetooth', centre.bluetooth)),
    'bluetooth_plus': ('Ajouter un appareil', 'Casque, souris, téléphone', 'plus', BLEU, 'vers', ('blueman-manager',)),
    'imprimantes': ('Imprimantes', 'Ajouter ou régler une imprimante', 'impr', GRIS, 'vers', ('system-config-printer',)),
    'scanner': ('Scanner', 'Numériser un papier', 'scan', CIEL, 'vers', ('simple-scan',)),
    'souris': ('Souris et pavé tactile', 'Vitesse, bouton principal, défilement', 'souris', GRIS, 'vers', ('lxqt-config-input',)),
    'clavier': ('Clavier', 'Disposition des touches', 'clavier', GRIS, 'vers', ('lxqt-config-input',)),
    'raccourcis': ('Raccourcis clavier', '', 'clavier', GRIS, 'vers', ('lxqt-config-globalkeyshortcuts',)),
    'telephone': ('Mon téléphone', 'Photos, fichiers et notifications', 'telephone', BLEU, 'vers', ('kdeconnect-app',)),
    'partage': ('Envoyer à un appareil proche', 'Téléphone ou ordinateur, sans câble ni compte', 'telephone', VERT, 'vers', ('pixel-os-logiciels', '--ouvre', 'partage')),
    'cleusb': ('Créer une clé USB', '', 'usb', CIEL, 'vers', ('isoimagewriter',)),
    'wifi': ('Wi-Fi', '', 'globe', CIEL, 'bascule', ('wifi', lambda oui: commande('nmcli', 'radio', 'wifi', 'on' if oui else 'off'))),
    'wifi_choix': ('Choisir un réseau', 'Pix cherche les réseaux autour de vous', 'globe', CIEL, 'vers', pix('Internet')),
    'avion': ('Mode avion', 'Coupe toutes les connexions sans fil', 'fleche', ORANGE, 'bascule', ('avion', centre.avion)),
    'fonds': ('Choisissez votre image', '', 'photo', CIEL, 'special', 'fonds'),
    'teinte': ('Choisissez votre mode', 'Clair le jour, sombre le soir', 'demi', ENCRE, 'special', 'teinte'),
    'couleurs': ('Couleur d’accentuation', '', 'gouttes', ROSE, 'special', 'couleurs'),
    'dossiers': ('Couleur des dossiers', 'Celle des dossiers dans Fichiers et sur le bureau', 'dossier', ORANGE, 'special', 'dossiers'),
    'icones': ('Style des icônes', 'Celles des logiciels et des dossiers', 'plus', VIOLET, 'special', 'icones'),
    'grossit': ('Dock qui grossit', 'Les icônes s’agrandissent sous la souris', 'loupe', CIEL, 'bascule', ('grossit', grossit)),
    'sons': ('Petits sons', 'Un son léger quand vous cliquez ou ouvrez un menu', 'son', ROSE, 'bascule', ('sons', sonne_ou_non)),
    'apparences': ('Choisissez votre habillage', '', 'fenetres', BLEU, 'special', 'apparences'),
    'effets': ('Effets de transparence', 'Automatique : selon la force de votre PC', 'gouttes', VIOLET, 'special', 'effets'),
    'verrouiller': ('Verrouiller maintenant', 'Votre mot de passe sera demandé pour revenir', 'cadenas', GRIS, 'vers', ('lxqt-leave', '--lockscreen')),
    'retirer': ('Applications installées', 'Voir, mettre à jour ou désinstaller', 'fenetres', BLEU, 'vers', ('plasma-discover', '--mode', 'installed')),
    'ajouter': ('Ajouter des applications', '', 'sac', VERT, 'vers', ('plasma-discover',)),
    'outils': ('Outils avancés', 'Montre le terminal et les réglages techniques', 'cle', GRIS, 'bascule', ('outils', lambda oui: lance('pixel-os', 'outils', 'oui' if oui else 'non'))),
    'ouvrir_avec': ('Ouvrir avec…', 'Quel logiciel ouvre quel fichier', 'lecteur', CIEL, 'vers', ('lxqt-config-file-associations',)),
    'demarrage': ('Ouverture de session', 'Ce qui se lance à l’allumage', 'marche', VERT, 'vers', ('lxqt-config-session',)),
    'motdepasse': ('Mot de passe', 'Le changer', 'cadenas', GRIS, 'vers', pix('Mot de passe')),
    'comptes': ('Autres utilisateurs', 'Ajouter ou retirer quelqu’un', 'user', CIEL, 'vers', ('lxqt-admin-user',)),
    'heure_auto': ('Régler l’heure automatiquement', '', 'horloge', ORANGE, 'bascule', ('heure_auto', regle_heure)),
    'heure': ('Date, heure et fuseau horaire', '', 'horloge', ORANGE, 'vers', ('lxqt-admin-time',)),
    'langue': ('Langue et région', 'Dates, nombres et monnaie', 'drapeau', ROUGE, 'vers', ('lxqt-config-locale',)),
    'loupe': ('Loupe', 'Agrandit ce qui est sous la souris', 'loupe', CIEL, 'bascule', ('loupe', vue('magnus'))),
    'clavier_ecran': ('Clavier à l’écran', 'Écrire avec la souris ou le doigt', 'clavier', GRIS, 'bascule', ('clavier_ecran', vue('onboard'))),
    'voix': ('Lecture à voix haute', 'Une voix lit ce qui est à l’écran', 'bulle', VIOLET, 'bascule', ('voix', vue('orca'))),
    'recents': ('Documents récents', 'Effacer la liste montrée dans les menus', 'lecteur', CIEL, 'geste', ('Effacer', lambda: Gtk.RecentManager.get_default().purge_items())),
    'reparer': ('Réparer', 'Pix vérifie Internet, le son, l’imprimante, les mises à jour et la place libre', 'cle', VERT, 'vers', pix('Réparer')),
    'pilotes': ('Pilotes', 'Ceux de cet ordinateur, et ceux qui manquent', 'cle', BLEU, 'vers', pix('Pilotes')),
    'protection': ('Protection', 'Correctifs, pare-feu et VPN gratuit', 'bouclier', VERT, 'vers', pix('Protection')),
    'prive': ('Rien n’est envoyé à l’ASBL Pixel’s', 'Vos réglages et vos fichiers restent sur cet ordinateur', 'bouclier', VERT, 'info', lambda: ''),
    'maj': ('Mises à jour', 'Voir s’il y a du nouveau', 'boucle', VERT, 'geste', ('Vérifier', lambda: maj.voir())),
    'sauvegarde': ('Sauvegarder mes documents', 'Une copie régulière sur un disque externe', 'bouclier', VERT, 'vers', ('deja-dup',)),
    'windows': ('Récupérer depuis Windows', 'Pix copie vos documents, vos photos et vos favoris', 'fenetres', BLEU, 'vers', pix('Windows')),
    'retour': ('Revenir à un état précédent', 'Remet le système comme avant, sans toucher aux documents', 'retour', ORANGE, 'vers', ('timeshift-launcher',)),
    'modele': ('Modèle', 'Utile pour trouver une pièce ou un chargeur', 'fenetres', CIEL, 'fiche', 0),
    'genre': ('Type', '', 'ecran', CIEL, 'fiche', 0),
    'serie': ('Numéro de série', 'Demandé pour une garantie. Votre mot de passe l’affiche', 'archive', CIEL, 'special', 'serie'),
    'bios': ('BIOS', 'Le programme qui allume l’ordinateur', 'activite', CIEL, 'fiche', 0),
    'coeurs': ('Cœurs et vitesse', '', 'eclair', GRIS, 'fiche', 0),
    'memoire_prise': ('Mémoire utilisée', '', 'fenetres', BLEU, 'fiche', 0),
    'graphique': ('Carte graphique', '', 'photo', VIOLET, 'fiche', 0),
    'disques': ('Disques', 'Marque, taille et type', 'archive', GRIS, 'fiche', 0),
    'chiffre': ('Disque chiffré', 'Illisible pour un voleur', 'cadenas', GRIS, 'fiche', 0),
    'dalle': ('Écran', '', 'ecran', ORANGE, 'fiche', 0),
    'carte_son': ('Carte son', '', 'son', ROSE, 'fiche', 0),
    'batterie': ('Batterie', '', 'batterie', VERT, 'fiche', 0),
    'usure': ('État de la batterie', 'Sous 60 %, pensez à la remplacer', 'batterie', VERT, 'fiche', 0),
    'connexion': ('Connexion', '', 'globe', BLEU, 'fiche', 0),
    'ip': ('Adresse IP', 'Dans votre réseau, à la maison', 'globe', BLEU, 'fiche', 0),
    'mac': ('Adresse MAC', 'Le numéro de chaque carte réseau', 'globe', BLEU, 'fiche', 0),
    'carte_reseau': ('Carte réseau', '', 'globe', BLEU, 'fiche', 0),
    'installe': ('Installé le', '', 'horloge', VERT, 'fiche', 0),
    'dernier': ('Dernière mise à jour d’un logiciel', '', 'boucle', VERT, 'fiche', 0),
    'allume': ('Allumé depuis', '', 'horloge', VERT, 'fiche', 0),
    'suivi': ('Correctifs de sécurité', 'Assurés par Debian, puis par son équipe de suivi prolongé', 'bouclier', VERT, 'info', lambda: 'Jusqu’en août 2028, puis juin 2030'),
    'debian': ('Base du système', '', 'archive', GRIS, 'fiche', 0),
    'noyau': ('Noyau', '', 'activite', GRIS, 'fiche', 0),
    'bureau': ('Bureau', '', 'fenetres', GRIS, 'fiche', 0),
    'amorce': ('Démarrage', '', 'marche', GRIS, 'fiche', 0),
    'aide_tel': ('Téléphone', 'Prenez rendez-vous avant d’apporter un appareil', 'telephone', VERT, 'info', lambda: '+32 456 96 03 28'),
    'aide_whatsapp': ('WhatsApp', 'Écrire à l’ASBL Pixel’s', 'bulle', VERT, 'vers', ('xdg-open', 'https://wa.me/32456960328')),
    'aide_mail': ('E-mail', 'infos@asblpixels.be', 'mail', BLEU, 'vers', ('xdg-open', 'mailto:infos@asblpixels.be')),
    'aide_site': ('Site', 'www.asblpixels.be', 'globe', CIEL, 'vers', ('xdg-open', 'https://www.asblpixels.be')),
    'aide_guide': ('Guide d’utilisation', 'Tout Pixel OS, expliqué pas à pas', 'lecteur', ORANGE, 'vers', ('xdg-open', 'https://github.com/asblPixels/Pixel-OS-/blob/main/docs/utiliser.md')),
    'aide_mentions': ('Mentions légales et licences', 'Éditeur, vie privée, garantie', 'aide', GRIS, 'vers', ('xdg-open', f'{NOUS}/a-propos.html')),
    'avance': ('Tous les réglages de LXQt', 'La liste technique complète', 'cle', GRIS, 'vers', ('lxqt-config',)),
}

# Les mêmes choses, dites comme la personne en a l'habitude
MOTS = {
    'windows': {'douce': 'Éclairage nocturne', 'voix': 'Narrateur', 'couleurs': 'Choisir votre couleur d’accentuation', 'teinte': 'Choisir votre couleur', 'retirer': 'Applications et fonctionnalités'},
    'windows11': {'douce': 'Éclairage nocturne', 'voix': 'Narrateur', 'teinte': 'Choisir votre mode', 'disque': 'Stockage local'},
    'mac': {'teinte': 'Apparence', 'couleurs': 'Couleur d’accentuation', 'voix': 'Lecture vocale', 'loupe': 'Zoom', 'douce': 'Couleurs chaudes le soir', 'disque': 'Disque interne', 'version': 'Système', 'memoire': 'Mémoire', 'nom': 'Nom',
            'demarrage': 'Ouvrir avec la session', 'sauvegarde': 'Sauvegarde automatique', 'second': 'Disposition des moniteurs'},
    'gnome': {'couleurs': 'Ma couleur', 'dossiers': 'Mes dossiers', 'teinte': 'Clair ou sombre', 'apparences': 'Je me sens chez moi avec', 'fonds': 'Mon fond d’écran', 'effets': 'Beaux effets'},
}


class P:
    """Une page : son nom, son dessin, et ses groupes [(titre, [réglage ou P])]."""
    def __init__(self, cle, nom, sous, forme, teinte, *groupes):
        self.cle, self.nom, self.sous, self.forme, self.teinte, self.pere = cle, nom, sous, forme, teinte, None
        self.groupes = [g if isinstance(g, tuple) else ('', g) for g in groupes]
        for f in self.filles(): f.pere = self

    def filles(self): return [r for _, g in self.groupes for r in g if isinstance(r, P)]


def pages(noms):
    """Les pages de détail, communes ; noms : leur titre dans ce plan."""
    d = {
        'ecran': ('ecran', CIEL, ('Luminosité et couleur', ['lumiere', 'douce']), ('Affichages', ['resolution', 'second'])),
        'son': ('son', ROSE, ('Sortie', ['volume', 'sortie']), ('Entrée', ['micro'])),
        'notifs': ('cloche', ROUGE, ['avis_place', 'avis_duree']),
        'energie': ('eclair', VERT, ['mode', 'veille']),
        'stockage': ('archive', GRIS, ['disque', 'retirer']),
        'infos': ('ecran', BLEU, ('Cet ordinateur', ['nom', 'modele', 'genre', 'serie', 'bios']), ('Puissance', ['processeur', 'coeurs', 'memoire', 'memoire_prise', 'graphique']), ('Stockage', ['disque', 'disques', 'chiffre']),
                  ('Écran, son et batterie', ['dalle', 'carte_son', 'batterie', 'usure']), ('Internet', ['connexion', 'ip', 'mac', 'carte_reseau']),
                  ('Pixel OS', ['version', 'installe', 'dernier', 'allume', 'suivi', 'debian', 'noyau', 'bureau', 'amorce']), ('Entretien', ['maj', 'pilotes', 'reparer', 'avance']),
                  ('Aide et contact', ['aide_tel', 'aide_whatsapp', 'aide_mail', 'aide_site', 'aide_guide', 'aide_mentions'])),
        'bluetooth': ('bluetooth', BLEU, ['bluetooth', 'bluetooth_plus']),
        'imprimantes': ('impr', GRIS, ['imprimantes', 'scanner']),
        'souris': ('souris', GRIS, ['souris']),
        'clavier': ('clavier', GRIS, ['clavier', 'raccourcis', 'clavier_ecran']),
        'telephone': ('telephone', BLEU, ['telephone', 'partage']),
        'usb': ('usb', CIEL, ['cleusb']),
        'wifi': ('globe', CIEL, ['wifi', 'wifi_choix']),
        'reseau': ('globe', BLEU, ['wifi', 'wifi_choix', 'avion']),
        'avion': ('fleche', ORANGE, ['avion']),
        'fonds': ('photo', CIEL, ['fonds']),
        'couleurs': ('gouttes', ROSE, ['teinte', 'couleurs', 'icones', 'dossiers', 'effets', 'grossit', 'sons']),
        'themes': ('fenetres', BLEU, ['apparences']),
        'verrou': ('cadenas', GRIS, ['verrouiller', 'motdepasse', 'veille']),
        'applis': ('fenetres', BLEU, ['retirer', 'ajouter', 'outils']),
        'defaut': ('lecteur', CIEL, ['ouvrir_avec']),
        'demarrage': ('marche', VERT, ['demarrage']),
        'connexion': ('cadenas', GRIS, ['motdepasse', 'verrouiller']),
        'comptes': ('user', CIEL, ['motdepasse', 'comptes']),
        'heure': ('horloge', ORANGE, ['heure_auto', 'heure']),
        'langue': ('drapeau', ROUGE, ['langue', 'clavier']),
        'vue': ('oeil', BLEU, ('Vision', ['loupe', 'douce', 'voix']), ('Clavier', ['clavier_ecran'])),
        'prive': ('bouclier', VERT, ['protection', 'prive', 'recents', 'verrouiller']),
        'maj': ('boucle', VERT, ['maj', 'reparer']),
        'sauvegarde': ('bouclier', VERT, ['sauvegarde', 'windows']),
        'retour': ('retour', ORANGE, ['retour']),
    }
    return {c: P(c, n, '', d[c][0], d[c][1], *d[c][2:]) for c, n in noms.items()}


def plan_10():
    p = pages(dict(ecran='Affichage', son='Son', notifs='Notifications et actions', energie='Alimentation et mise en veille', stockage='Stockage', infos='Informations système', bluetooth='Appareils Bluetooth et autres',
                   imprimantes='Imprimantes et scanners', souris='Souris', clavier='Saisie', usb='USB', telephone='Votre téléphone', wifi='Wi-Fi', avion='Mode Avion', fonds='Arrière-plan', couleurs='Couleurs', verrou='Écran de verrouillage',
                   themes='Thèmes', applis='Applications et fonctionnalités', defaut='Applications par défaut', demarrage='Démarrage', connexion='Options de connexion', comptes='Famille et autres utilisateurs', heure='Date et heure',
                   langue='Langue', vue='Vision et clavier', prive='Général', maj='Mises à jour', sauvegarde='Sauvegarde', retour='Récupération'))
    def c(cle, nom, sous, forme, teinte, *f): return P(cle, nom, sous, forme, teinte, [p[x] for x in f])
    return [[c('systeme', 'Système', 'Affichage, son, notifications, alimentation', 'ecran', CIEL, 'ecran', 'son', 'notifs', 'energie', 'stockage', 'infos'),
             c('peripheriques', 'Périphériques', 'Bluetooth, imprimantes, souris', 'impr', GRIS, 'bluetooth', 'imprimantes', 'souris', 'clavier', 'usb'),
             c('tel', 'Téléphone', 'Relier votre téléphone', 'telephone', BLEU, 'telephone'),
             c('internet', 'Réseau et Internet', 'Wi-Fi, mode Avion', 'globe', BLEU, 'wifi', 'avion'),
             c('perso', 'Personnalisation', 'Arrière-plan, couleurs, thèmes', 'gouttes', ROSE, 'fonds', 'couleurs', 'verrou', 'themes'),
             c('apps', 'Applications', 'Désinstaller, applications par défaut', 'fenetres', VIOLET, 'applis', 'defaut', 'demarrage'),
             c('compte', 'Comptes', 'Mot de passe, autres utilisateurs', 'user', CIEL, 'connexion', 'comptes'),
             c('temps', 'Heure et langue', 'Date, région, clavier', 'horloge', ORANGE, 'heure', 'langue'),
             c('ergonomie', 'Options d’ergonomie', 'Loupe, narrateur, clavier à l’écran', 'oeil', BLEU, 'vue'),
             c('vieprivee', 'Confidentialité', 'Documents récents, verrouillage', 'cadenas', GRIS, 'prive'),
             c('securite', 'Mise à jour et sécurité', 'Mises à jour, sauvegarde, récupération', 'boucle', VERT, 'maj', 'sauvegarde', 'retour')]]


def plan_11():
    p = pages(dict(ecran='Affichage', son='Son', notifs='Notifications', energie='Alimentation et batterie', stockage='Stockage', retour='Récupération', infos='Informations système', imprimantes='Imprimantes et scanners',
                   telephone='Appareils mobiles', souris='Souris', usb='USB', wifi='Wi-Fi', fonds='Arrière-plan', couleurs='Couleurs', themes='Thèmes', verrou='Écran de verrouillage', applis='Applications installées',
                   defaut='Applications par défaut', demarrage='Démarrage', connexion='Options de connexion', comptes='Autres utilisateurs', heure='Date et heure', langue='Langue et région', clavier='Saisie', sauvegarde='Sauvegarde'))
    sous = dict(ecran='Moniteurs, luminosité, éclairage nocturne', son='Niveaux, sortie, entrée', notifs='Alertes des applications', energie='Mise en veille, mode d’alimentation', stockage='Espace de stockage', retour='Revenir à un état précédent',
                infos='Spécifications de l’appareil, version', imprimantes='Ajouter une imprimante, numériser', telephone='Relier votre téléphone', souris='Boutons, vitesse du pointeur', usb='Créer une clé', wifi='Se connecter, choisir un réseau',
                fonds='Image d’arrière-plan', couleurs='Mode clair ou sombre, couleur d’accentuation, transparence', themes='Changer tout l’habillage', verrou='Verrouillage et mise en veille', applis='Désinstaller, ajouter',
                defaut='Quel logiciel ouvre quel fichier', demarrage='Ce qui se lance à l’allumage', connexion='Mot de passe', comptes='Ajouter quelqu’un à ce PC', heure='Fuseau horaire, réglage automatique', langue='Langue, format des dates', clavier='Clavier et raccourcis', sauvegarde='Copier vos documents')
    for c, s in sous.items(): p[c].sous = s
    def g(*f): return [p.get(x, x) for x in f]
    return [[P('systeme', 'Système', '', 'ecran', CIEL, g('ecran', 'son', 'notifs', 'energie', 'stockage', 'retour', 'infos')),
             P('bluetooth', 'Bluetooth et appareils', '', 'bluetooth', BLEU, ['bluetooth', 'bluetooth_plus', 'partage'], g('imprimantes', 'telephone', 'souris', 'usb')),
             P('reseau', 'Réseau et Internet', '', 'globe', CIEL, g('wifi', 'avion')),
             P('perso', 'Personnalisation', '', 'gouttes', ROSE, g('fonds', 'couleurs', 'themes', 'verrou')),
             P('apps', 'Applications', '', 'fenetres', BLEU, g('applis', 'defaut', 'demarrage')),
             P('compte', 'Comptes', '', 'user', VERT, g('connexion', 'comptes', 'sauvegarde')),
             P('temps', 'Heure et langue', '', 'horloge', CIEL, g('heure', 'langue', 'clavier')),
             P('vue', 'Accessibilité', '', 'oeil', BLEU, ('Vision', ['loupe', 'voix', 'douce']), ('Interaction', ['clavier_ecran'])),
             P('prive', 'Confidentialité et sécurité', '', 'bouclier', GRIS, ['protection', 'prive', 'recents', 'verrouiller']),
             P('maj', 'Mises à jour', '', 'boucle', VERT, ['maj', 'reparer'])]]


def plan_mac():
    p = pages(dict(infos='Informations', maj='Mise à jour de logiciels', stockage='Stockage', heure='Date et heure', langue='Langue et région', demarrage='Ouverture', applis='Applications', sauvegarde='Sauvegardes', retour='Revenir en arrière',
                   wifi='Wi-Fi', bluetooth='Bluetooth', reseau='Réseau', energie='Énergie', vue='Accessibilité', ecran='Moniteurs', fonds='Fond d’écran', notifs='Notifications', son='Son', verrou='Écran verrouillé', prive='Confidentialité et sécurité',
                   comptes='Utilisateurs et groupes', clavier='Clavier', souris='Souris', imprimantes='Imprimantes et scanners', telephone='Téléphone', defaut='Ouvrir avec'))
    general = P('general', 'Général', 'Les réglages principaux de cet ordinateur : mises à jour, langue, stockage.', 'roue', GRIS, [p[x] for x in ('infos', 'maj', 'stockage')],
                [p[x] for x in ('heure', 'langue', 'demarrage', 'applis', 'defaut')], [p[x] for x in ('sauvegarde', 'retour')])
    apparence = P('couleurs', 'Apparence', '', 'demi', ENCRE, ['teinte', 'couleurs', 'icones', 'dossiers', 'effets', 'grossit', 'sons'])
    dock = P('themes', 'Bureau et Dock', '', 'fenetres', ENCRE, ['apparences'])
    return [[p['wifi'], p['bluetooth'], p['reseau'], p['energie']], [general, p['vue'], apparence, dock, p['ecran'], p['fonds']], [p['notifs'], p['son']],
            [p['verrou'], p['prive'], p['comptes']], [p['clavier'], p['souris'], p['imprimantes'], p['telephone']]]


def plan_pixel():
    return [[P('perso', 'À ma façon', '', 'gouttes', ROSE, ['apparences'], ['teinte', 'couleurs', 'icones', 'dossiers', 'effets', 'grossit', 'sons'], ['fonds']),
             P('reseau', 'Internet', '', 'globe', BLEU, ['wifi', 'wifi_choix', 'avion']),
             P('ecran', 'Son et écran', '', 'son', ORANGE, ['volume', 'sortie', 'micro'], ['lumiere', 'douce', 'resolution', 'second'], ['avis_place', 'avis_duree']),
             P('vue', 'Mieux voir, mieux entendre', '', 'oeil', VIOLET, ['loupe', 'voix', 'clavier_ecran', 'douce']),
             P('imprimantes', 'Mes appareils', '', 'impr', CIEL, ['imprimantes', 'scanner'], ['bluetooth', 'bluetooth_plus', 'telephone', 'partage'], ['souris', 'clavier']),
             P('applis', 'Mes logiciels', '', 'sac', VERT, ['ajouter', 'retirer', 'ouvrir_avec', 'outils']),
             P('comptes', 'Moi et ma famille', '', 'user', CIEL, ['motdepasse', 'comptes'], ['heure_auto', 'heure', 'langue']),
             P('energie', 'Énergie', '', 'eclair', VERT, ['mode', 'veille']),
             P('maj', 'Mises à jour et sauvegarde', '', 'boucle', VERT, ['maj', 'reparer', 'sauvegarde', 'windows', 'retour']),
             P('prive', 'Protection et vie privée', '', 'bouclier', GRIS, ['protection', 'prive', 'recents', 'verrouiller']),
             pages(dict(infos='À propos'))['infos']]]


PLANS = {'windows': plan_10, 'windows11': plan_11, 'mac': plan_mac, 'gnome': plan_pixel}
TITRES = {'windows': 'Paramètres', 'windows11': 'Paramètres', 'mac': 'Réglages Système', 'gnome': 'Réglages'}
HABILLAGES = {'gnome': 'Pixel OS', 'givre': 'Givre', 'obsidienne': 'Obsidienne', 'prisme': 'Prisme', 'windows': 'Façon Windows 10', 'windows11': 'Façon Windows 11', 'mac': 'Façon Mac'}


def bouton(dedans, action, *classes, nom=''):
    b = classe(Gtk.Button(child=dedans), *classes)
    if nom: b.get_accessible().set_name(nom)
    b.connect('clicked', lambda _: action())
    return b


def vide(w):
    for e in w.get_children(): e.destroy()


class Reglages(Ecran):
    ici, feuille_reg = None, None

    def __init__(self, cle=None, taille=(1060, 690)):
        super().__init__(TITRES[apparence()])
        self.set_decorated(True); self.set_resizable(True); self.set_skip_taskbar_hint(False)
        self.set_role('pixel-os-reglages')  # une fenêtre comme les autres : bords et coins du thème
        self.set_icon_name('preferences-system')
        self.set_wmclass('lxqt-config', 'lxqt-config')  # le dock et la barre y reconnaissent leur bouton « Réglages »
        ecran = Gdk.Display.get_default()
        zone = (ecran.get_primary_monitor() or ecran.get_monitor(0)).get_workarea()
        self.set_default_size(min(taille[0], zone.width - 40), min(taille[1], zone.height - 60))
        self.set_position(Gtk.WindowPosition.CENTER)
        classe(self, 'reg')
        self.habille()
        self.e, self.fiche, self.plan, self.page = {}, {}, PLANS[self.style](), None
        self.toutes = [x for g in self.plan for p in g for x in (p, *p.filles())]
        self.champ = Gtk.Entry(placeholder_text={'windows': 'Rechercher un paramètre', 'windows11': 'Rechercher un paramètre', 'mac': 'Rechercher', 'gnome': 'Que voulez-vous régler ?'}[self.style], primary_icon_name='system-search-symbolic')
        self.champ.get_accessible().set_name('Rechercher un réglage')
        self.champ.connect('changed', lambda _: self.cherche())
        self.gauche = classe(Gtk.Box(orientation=Gtk.Orientation.VERTICAL), 'cote')
        self.droite = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.rouleau = classe(Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, child=self.droite), 'page')
        tout = Gtk.Box()
        tout.pack_start(self.gauche, False, False, 0)
        tout.pack_start(self.rouleau, True, True, 0)
        self.add(tout)
        self.connect('destroy', self.fini)
        self.connect('key-press-event', self.touche)
        if self.style != 'windows': self.colonne()
        depart = next((p for p in self.toutes if p.cle == cle), None)
        self.va(depart or (None if self.style == 'windows' else self.plan[1][0] if self.style == 'mac' else self.plan[0][0]))
        self.show_all()
        self.gauche.set_visible(self.page is not None)
        self.set_focus(None)  # la recherche garde son invite ; taper la remplit quand même
        self.relit()

    def fini(self, _):
        if Reglages.ici is self: Reglages.ici = None

    def touche(self, _, e):
        if e.keyval == Gdk.KEY_Escape:
            if self.champ.get_text(): self.champ.set_text('')
            elif self.page and (self.page.pere or self.style == 'windows'): self.va(self.page.pere if self.style != 'windows' else None)
            else: self.destroy()
            return True
        if e.keyval == Gdk.KEY_f and e.state & Gdk.ModifierType.CONTROL_MASK: self.champ.grab_focus(); return True
        if not isinstance(self.get_focus(), Gtk.Entry) and not e.state & (Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.MOD1_MASK) and chr(Gdk.keyval_to_unicode(e.keyval) or 32).isalnum():
            self.champ.grab_focus()  # la touche s'écrit ensuite dans le champ
        return False

    def relit(self):
        def pret(e):
            if Reglages.ici is not self: return
            self.e = e
            if not self.champ.get_text(): self.va(self.page, garde=True)
        def lue(f):
            if Reglages.ici is not self: return
            self.fiche = f
            if self.page and self.page.cle == 'infos' and not self.champ.get_text(): self.va(self.page, garde=True)
        au_calme(etat, pret)
        au_calme(infos.fiche, lue)

    def habille(self):
        s, t = self.style, self.teintes
        rond = {'windows': 0, 'windows11': 7, 'mac': 12, 'gnome': 18}[s]
        mac_nav = s == 'mac'
        if Reglages.feuille_reg is None:
            Reglages.feuille_reg = Gtk.CssProvider()
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), Reglages.feuille_reg, Gtk.STYLE_PROVIDER_PRIORITY_USER + 2)
        page = t['fond'] if s == 'windows' else t['creux']
        Reglages.feuille_reg.load_from_data(CSS.format(
            page=page, cote=t['creux'] if s != 'mac' else t['bouton'], carte=page if s == 'windows' else t['fond'], bord='transparent' if s == 'windows' else t['trait'],
            rond=rond, rond_t=max(rond - 4, 0) + (4 if rond else 0), rond_b=min(rond, 6), rond_nav={'windows': 0, 'windows11': 6, 'mac': 8, 'gnome': 14}[s], pad_nav={'windows': '9px 12px 9px 0', 'mac': '3px 8px', 'gnome': '9px 12px'}.get(s, '6px 10px 6px 0'),
            nav_ici=t['plein'] if mac_nav else t['choisi'] if s == 'gnome' else t['survol'], nav_encre='#FFFFFF' if mac_nav else t['encre'], pastille=0 if s == 'windows' else 18,
            t_grand={'windows': 28, 'windows11': 26, 'mac': 20, 'gnome': 28}[s],
            pastilles=''.join(f'.reg button.pastille.{n}, .reg button.pastille.{n}:hover {{ background-color: {c[3]}; }}\n' for n, c in COULEURS.items()), **t).encode())

    # --- La colonne de gauche

    def identite(self, haut):
        nom = GLib.get_real_name()
        nom = nom if nom not in ('', 'Unknown') else GLib.get_user_name()
        return boite(False, 12, dessin('user', haut, fond=self.teintes['plein']), boite(True, 0, texte(nom.capitalize(), 'nom'), texte('Compte de cet ordinateur', 'note'), valign=Gtk.Align.CENTER))

    def lien(self, p, petite=False):
        t = {'windows': 20, 'windows11': 22, 'mac': 22, 'gnome': 30}[self.style]
        img = dessin(p.forme, t, fond=self.teinte(p.teinte))
        dedans = boite(False, 11, img, texte(p.nom, ellipsize=3, valign=Gtk.Align.CENTER))
        if self.style.startswith('windows'): dedans = boite(False, 8, classe(Gtk.Box(valign=Gtk.Align.CENTER), 'repere'), dedans)
        ouverte = self.page and (p is self.page or p is self.page.pere)
        return bouton(dedans, lambda: self.va(p), 'nav', *(('ici',) if ouverte else ()), nom=p.nom)

    def teinte(self, c): return {ENCRE: '#4A5764'}.get(c, c) if self.nuit else c

    def colonne(self):
        vide(self.gauche)
        self.gauche.set_size_request({'windows': 290, 'windows11': 290, 'mac': 238, 'gnome': 286}[self.style], -1)
        if self.champ.get_parent(): self.champ.get_parent().remove(self.champ)
        liste = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, margin=10)
        haut = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin=14, margin_bottom=4)
        if self.style == 'windows':
            cat = self.page.pere or self.page
            liste.set_property('margin', 0)
            liste.pack_start(bouton(boite(False, 12, Gtk.Image(icon_name='go-home-symbolic', pixel_size=18), texte('Accueil')), lambda: self.va(None), 'nav', nom='Accueil des paramètres'), False, False, 0)
            liste.get_children()[0].set_margin_start(12)
            haut.set_margin_bottom(10)
            haut.pack_start(self.champ, False, False, 0)
            liste.pack_start(haut, False, False, 0)
            liste.pack_start(texte(cat.nom, 'groupe', margin=14, margin_top=6), False, False, 0)
            for p in cat.filles(): liste.pack_start(self.lien(p), False, False, 0)
        else:
            if self.style == 'mac': haut.pack_start(self.champ, False, False, 0); haut.pack_start(self.identite(40), False, False, 0)
            else: haut.pack_start(self.identite(52), False, False, 0); haut.pack_start(self.champ, False, False, 0)
            self.gauche.pack_start(haut, False, False, 0)
            for n, groupe in enumerate(self.plan):
                if n: liste.pack_start(Gtk.Box(height_request=10), False, False, 0)
                for p in groupe: liste.pack_start(self.lien(p), False, False, 0)
        self.gauche.pack_start(Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, child=liste), True, True, 0)
        self.gauche.show_all()

    # --- La page de droite

    def va(self, p, garde=False):
        """Ouvre une page ; None : l'accueil des Paramètres façon Windows 10."""
        if self.style == 'windows' and p and p.pere is None and p.filles(): p = p.filles()[0]
        place = self.rouleau.get_vadjustment().get_value() if garde else 0
        self.page = p
        self.gauche.set_visible(p is not None)
        if self.champ.get_text(): self.champ.set_text('')
        vide(self.droite)
        if p is None: self.accueil()
        else:
            if not garde: self.colonne()
            self.montre(p)
        self.droite.show_all()
        GLib.idle_add(lambda: self.rouleau.get_vadjustment().set_value(place) and False)

    def accueil(self):
        if self.champ.get_parent(): self.champ.get_parent().remove(self.champ)
        haut = Gtk.Box(margin=26, margin_bottom=8)
        haut.pack_start(self.identite(64), False, False, 0)
        self.champ.set_size_request(300, -1); self.champ.set_valign(Gtk.Align.CENTER)
        haut.pack_end(self.champ, False, False, 0)
        grille = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=4, min_children_per_line=2, homogeneous=True, row_spacing=10, column_spacing=10, margin=20, valign=Gtk.Align.START)
        for p in self.plan[0]:
            img = dessin(p.forme, 40, fond=self.teinte(p.teinte))
            grille.add(bouton(boite(False, 14, img, boite(True, 1, texte(p.nom, 'nom', max_width_chars=20), texte(p.sous, 'note', max_width_chars=22), valign=Gtk.Align.CENTER)), lambda p=p: self.va(p), 'cat', nom=p.nom))
        for c in grille.get_children(): c.set_can_focus(False)
        self.droite.pack_start(haut, False, False, 0)
        self.droite.pack_start(grille, False, False, 0)

    def montre(self, p):
        s = self.style
        corps = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing={'windows': 6, 'windows11': 6, 'mac': 16, 'gnome': 16}[s], margin=28 if s != 'mac' else 22, margin_top=22 if s != 'mac' else 16)
        if p.pere and s != 'windows':
            chemin = boite(False, 10, bouton(texte(p.pere.nom, 'grand' if s == 'windows11' else 'nom'), lambda: self.va(p.pere), 'nav', nom=f'Retour à {p.pere.nom}'), texte('›', 'grand'), texte(p.nom, 'grand'))
            corps.pack_start(chemin, False, False, 0)
        else: corps.pack_start(texte(p.nom, 'grand', margin_bottom=8), False, False, 0)
        if s == 'mac' and p.sous and not p.pere:
            corps.pack_start(classe(boite(True, 8, dessin(p.forme, 60, fond=self.teinte(p.teinte)), texte(p.nom, 'titre', centre=True), texte(p.sous, 'note', centre=True, max_width_chars=50), margin=0), 'carte', 'rang'), False, False, 0)
        if s == 'windows11' and p.cle == 'systeme': corps.pack_start(self.entete(), False, False, 6)
        for titre, rangs in p.groupes:
            faits = [w for w in (self.rang(r) for r in rangs if s != 'windows' or not isinstance(r, P)) if w]
            if not faits: continue
            if titre: corps.pack_start(texte(titre, 'groupe', margin_top=10), False, False, 2)
            if s in ('mac', 'gnome'):  # un seul cadre, des lignes entre les réglages
                cadre = classe(Gtk.Box(orientation=Gtk.Orientation.VERTICAL), 'carte')
                for n, w in enumerate(faits):
                    if n: cadre.pack_start(classe(Gtk.Box(margin_start=16, margin_end=16), 'trait'), False, False, 0)
                    cadre.pack_start(w, False, False, 0)
                corps.pack_start(cadre, False, False, 0)
            else:  # une carte par réglage
                for w in faits: corps.pack_start(classe(w, 'carte'), False, False, 0)
        if len(corps.get_children()) == 1: corps.pack_start(texte('Je regarde…' if not self.e else 'Cet ordinateur n’a rien à régler ici.', 'note'), False, False, 0)
        self.droite.pack_start(corps, True, True, 0)

    def entete(self):
        fond = next((l[10:] for l in lit(f'{CONFIG}/../pcmanfm-qt/lxqt/settings.conf').split('\n') if l.startswith('Wallpaper=')), f'{NOUS}/fond.jpg')
        nom, version = socket.gethostname(), lit('/opt/pixel-os/version')
        b = boite(False, 18, image(fond, 84), boite(True, 2, texte(nom, 'titre'), texte(f'Pixel OS {version}'.strip(), 'note'), valign=Gtk.Align.CENTER))
        return b

    def rang(self, r):
        """La ligne d'un réglage, ou None si ce PC ne l'a pas."""
        if isinstance(r, P):
            return bouton(self.ligne(r.nom, r.sous if self.style == 'windows11' else '', r.forme, r.teinte, texte('›', 'titre')), lambda: self.va(r), 'rang', nom=r.nom)
        nom, dit, forme, teinte, sorte, quoi = RANGS[r]
        nom = MOTS[self.style].get(r, nom)
        def pose(bout, sous=dit): return classe(self.ligne(nom, sous, forme, teinte, bout), 'rang')
        if sorte == 'vers':
            if not GLib.find_program_in_path(quoi[0]): return None
            return bouton(self.ligne(nom, dit, forme, teinte, texte('›', 'titre')), lambda: self.lance(quoi), 'rang', nom=nom)
        if sorte == 'info': return pose(texte(quoi(), 'note', max_width_chars=34, selectable=True, can_focus=False))
        if sorte == 'fiche':
            if r not in self.fiche: return None
            valeur = texte(self.fiche[r], 'note', max_width_chars=38, selectable=True, can_focus=False)
            valeur.set_justify(Gtk.Justification.RIGHT)
            return pose(valeur)
        if sorte == 'geste': return pose(bouton(texte(quoi[0]), lambda: self.geste(quoi[1]), nom=f'{quoi[0]} : {nom}'))
        if sorte == 'special': return getattr(self, f'piece_{quoi}')(nom, dit, forme, teinte)
        v = self.e.get(quoi[0])
        if v is None: return None
        if sorte == 'curseur':
            c = Regle(nom, v, quoi[1], quoi[2], self.carres)
            c.connect('value-changed', lambda c: self.e.__setitem__(quoi[0], round(c.get_value())))
            return pose(c)
        i = Gtk.Switch(active=v, valign=Gtk.Align.CENTER)
        i.get_accessible().set_name(nom)
        def change(i, _):
            self.e[quoi[0]] = i.get_active()
            au_calme(lambda oui=i.get_active(): quoi[1](oui))
        i.connect('notify::active', change)
        return pose(i)

    def ligne(self, nom, dit, forme, teinte, bout):
        l = Gtk.Box(spacing=14)
        petit = {'windows': 24, 'windows11': 26, 'mac': 24, 'gnome': 34}[self.style]
        l.pack_start(dessin(forme, petit, fond=self.teinte(teinte)), False, False, 0)
        l.pack_start(boite(True, 0, texte(nom, *(() if self.style != 'gnome' else ('nom',))), *([texte(dit, 'note', max_width_chars=60)] if dit else []), valign=Gtk.Align.CENTER), True, True, 0)
        bout.set_valign(Gtk.Align.CENTER)
        l.pack_end(bout, False, False, 0)
        return l

    def lance(self, mots):
        try: Gio.Subprocess.new(list(mots), Gio.SubprocessFlags.STDOUT_SILENCE | Gio.SubprocessFlags.STDERR_SILENCE)
        except GLib.Error as e: print(f'Réglages : {e.message}', flush=True)

    def geste(self, action): action()

    def refait(self, *mots):
        """L'habillage, le mode ou la couleur change : la fenêtre se redessine, au même endroit."""
        cle, dims = self.page.cle, self.get_size()
        def fini(_):
            if Reglages.ici is not self: return
            self.destroy()
            Reglages.ici = Reglages(cle, dims)
            Reglages.ici.present()
        self.droite.set_sensitive(False)
        au_calme(lambda: lance(*mots), fini)

    # --- Les pièces plus riches qu'une ligne

    def tuiles(self, choix, actuel, action, largeur=3):
        g = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=largeur, min_children_per_line=2, homogeneous=True, row_spacing=4, column_spacing=4)
        for valeur, nom, img in choix:
            g.add(bouton(boite(True, 5, img, texte(nom, *(('nom',) if valeur == actuel else ()), centre=True)), lambda v=valeur: v != actuel and action(v), 'tuile', *(('ici',) if valeur == actuel else ()), nom=nom + (' (choisi)' if valeur == actuel else '')))
        for c in g.get_children(): c.set_can_focus(False)
        return g

    def bloc(self, nom, dit, dedans):
        return classe(boite(True, 10, boite(True, 0, texte(nom, 'nom'), *([texte(dit, 'note')] if dit else [])), dedans), 'rang')

    def piece_apparences(self, nom, dit, *_):
        choix = [(a, n, image(f'{NOUS}/apparences/{a}/apercu.jpg', 78)) for a, n in HABILLAGES.items()]
        return self.bloc(nom, dit, self.tuiles(choix, habillage(), lambda a: self.refait('pixel-os', 'apparence', a), 4))

    def piece_teinte(self, nom, dit, *_):
        choix = [('clair', 'Clair', dessin('soleil', 56, fond='#C2570C')), ('sombre', 'Sombre', dessin('lune', 56, fond='#2B333D'))]
        return self.bloc(nom, dit, self.tuiles(choix, 'sombre' if sombre() else 'clair', lambda v: self.refait('pixel-os', 'theme', v), 4))

    def piece_couleurs(self, nom, dit, *_):
        rang = boite(False, 10)
        for n in COULEURS:
            b = bouton(Gtk.Box(), lambda n=n: self.refait('pixel-os', 'couleur', n), 'pastille', n, *(('ici',) if n == couleur() else ()), nom=f'{n.capitalize()}' + (' (choisie)' if n == couleur() else ''))
            b.set_tooltip_text(n.capitalize())
            rang.add(b)
        return self.bloc(nom, dit, rang)

    def piece_dossiers(self, nom, dit, *_):
        choix = [(n, n.capitalize(), vecteur(familles.dossier(famille(), base=None if n == familles.ORIGINE[famille()] else c))) for n, c in TEINTES.items()]
        def change(n): au_calme(lambda: lance('pixel-os', 'dossiers', n), lambda _: Reglages.ici is self and self.va(self.page, garde=True))
        return self.bloc(nom, dit, self.tuiles(choix, lit(f'{CONFIG}/dossiers', familles.ORIGINE[famille()]), change, 5))

    def piece_icones(self, nom, dit, *_):
        choix = [('auto', 'Comme l’habillage'), ('pix', 'Pix'), ('windows', 'Façon Windows'), ('mac', 'Façon Mac')]
        def vue(f): return boite(False, 4, *(vecteur(familles.icone(f, n, c, 38)) for n, c in (('globe', BLEU), ('photo', ORANGE), ('note', VIOLET))), halign=Gtk.Align.CENTER)
        auto = {'windows': 'windows', 'windows11': 'windows', 'mac': 'mac'}.get(self.style, 'pix')
        return self.bloc(nom, dit, self.tuiles([(f, n, vue(auto if f == 'auto' else f)) for f, n in choix], lit(f'{CONFIG}/icones', 'auto'), lambda f: self.refait('pixel-os', 'icones', f), 4))

    def choix(self, options, actuel, action, nom):
        """Une liste courte, à droite de la ligne."""
        c = Gtk.ComboBoxText()
        for v, n in options: c.append(v, n)
        c.set_active_id(actuel)
        c.get_accessible().set_name(nom)
        c.connect('changed', lambda c: action(c.get_active_id()))
        return c

    def piece_effets(self, nom, dit, forme, teinte):
        c = self.choix([('auto', 'Automatique'), ('riches', 'Toujours'), ('legers', 'Jamais')], lit(f'{CONFIG}/effets', 'auto'), lambda v: au_calme(lambda: lance('pixel-os', 'effets', v)), nom)
        return classe(self.ligne(nom, dit, forme, teinte, c), 'rang')

    def piece_modes(self, nom, dit, forme, teinte):
        noms = {'power-saver': 'Économie', 'balanced': 'Normal', 'performance': 'Rapide'}
        if len(self.e.get('modes') or ()) < 2: return None
        def change(v): self.e['mode'] = v; au_calme(lambda: lance('pixel-os', 'energie', v))
        return classe(self.ligne(nom, dit, forme, teinte, self.choix([(m, noms[m]) for m in self.e['modes']], self.e['mode'], change, nom)), 'rang')

    def piece_son(self, cle, nom, dit, forme, teinte):
        vus = self.e.get(cle)
        if not vus: return None
        c = self.choix([(n, m) for n, m, _ in vus], next((n for n, _, ici in vus if ici), None), lambda n: au_calme(lambda: appareils.choisit_son(n), lambda _: self.relit()), nom)
        for r in c.get_cells(): r.set_properties(ellipsize=3, width_chars=26, max_width_chars=26)  # certains noms sont très longs
        return classe(self.ligne(nom, dit, forme, teinte, c), 'rang')

    def piece_sortie(self, *a): return self.piece_son('sorties', *a)
    def piece_micro(self, *a): return self.piece_son('micros', *a)

    def change_ecran(self, neuf):
        """Essaie, puis demande : sans réponse, l'écran revient comme avant."""
        avant = appareils.maintenant(self.e['ecrans'])
        au_calme(lambda: appareils.applique(neuf), lambda bon: appareils.Garder(neuf, avant, self.relit) if bon else (appareils.applique(avant), self.relit()))

    def piece_resolution(self, nom, dit, forme, teinte):
        allumes = [e for e in self.e.get('ecrans') or () if e['mode']]
        if len(allumes) != 1 or len(allumes[0]['modes']) < 2: return None  # à deux écrans, chacun garde sa meilleure image
        e = allumes[0]
        modes = [(m, m.replace('x', ' × ') + (' (conseillé)' if m == e['ideal'] else '')) for m in e['modes'] if int(m.split('x')[1]) >= 720 or m == e['mode']]
        c = self.choix(modes, e['mode'], lambda m: self.change_ecran(['--output', e['nom'], '--mode', m, '--primary']), nom)
        return classe(self.ligne(nom, dit, forme, teinte, c), 'rang')

    def piece_second(self, nom, dit, forme, teinte):
        e = self.e.get('ecrans') or ()
        if len(e) < 2: return None
        if len(e) > 2: return bouton(self.ligne(nom, dit, forme, teinte, texte('›', 'titre')), lambda: self.lance(('lxqt-config-monitor',)), 'rang', nom=nom)
        options = [('cote', 'À côté : le bureau s’agrandit'), *([('copie', 'La même image')] if appareils.ordre(e, 'copie') else []), ('un', 'Seulement ' + appareils.appelle(e[0])), ('deux', 'Seulement ' + appareils.appelle(e[1]))]
        return classe(self.ligne(nom, dit, forme, teinte, self.choix(options, appareils.disposition(e), lambda v: self.change_ecran(appareils.ordre(e, v)), nom)), 'rang')

    def piece_avis_place(self, nom, dit, forme, teinte):
        places = [('top-right', 'En haut à droite'), ('top-center', 'En haut au milieu'), ('top-left', 'En haut à gauche'), ('bottom-right', 'En bas à droite'), ('bottom-center', 'En bas au milieu'), ('bottom-left', 'En bas à gauche')]
        return classe(self.ligne(nom, dit, forme, teinte, self.choix(places, appareils.avis('placement', 'bottom-right').strip('"'), lambda v: appareils.regle_avis('placement', v), nom)), 'rang')

    def piece_avis_duree(self, nom, dit, forme, teinte):
        durees = [('5', '5 secondes'), ('10', '10 secondes'), ('20', '20 secondes'), ('60', '1 minute')]
        ici = appareils.avis('server_decides', '10')
        if ici not in dict(durees): durees.insert(0, (ici, f'{ici} secondes'))
        return classe(self.ligne(nom, dit, forme, teinte, self.choix(durees, ici, lambda v: appareils.regle_avis('server_decides', v), nom)), 'rang')

    def piece_disque(self, nom, dit, forme, teinte):
        part, dit = disque()
        barre = Gtk.ProgressBar(fraction=part, width_request=210)
        barre.get_accessible().set_name(f'{nom}, rempli à {part:.0%}')
        return classe(self.ligne(nom, dit, forme, teinte, barre), 'rang')

    def piece_serie(self, nom, dit, forme, teinte):
        """Seul l'administrateur peut lire ce numéro : systemd le donne après le mot de passe."""
        if not os.path.exists(f'{infos.DMI}/product_serial'): return None
        place = Gtk.Box()
        def reponse(bus, r):
            try: t = bus.call_finish(r).unpack()[0]
            except GLib.Error as e:
                if 'NotAuthorized' in e.message or 'AccessDenied' in e.message or 'InteractiveAuthorization' in e.message: return b.set_sensitive(True)  # mot de passe refusé ou annulé
                t = 'Le fabricant ne l’a pas inscrit'
            vide(place)
            place.add(texte(t, 'note', selectable=True, can_focus=False)); place.show_all()
        def demande():
            b.set_sensitive(False)
            ou = 'org.freedesktop.hostname1'
            Gio.bus_get_sync(Gio.BusType.SYSTEM).call(ou, '/org/freedesktop/hostname1', ou, 'GetHardwareSerial', None, None, Gio.DBusCallFlags.ALLOW_INTERACTIVE_AUTHORIZATION, 120000, None, reponse)
        b = bouton(texte('Afficher'), demande, nom=f'Afficher : {nom}')
        place.add(b)
        return classe(self.ligne(nom, dit, forme, teinte, place), 'rang')

    def piece_fonds(self, nom, dit, *_):
        actuel = next((l[10:] for l in lit(f'{CONFIG}/../pcmanfm-qt/lxqt/settings.conf').split('\n') if l.startswith('Wallpaper=')), '')
        dossier, choix = f'{NOUS}/fonds', [('Pixel OS', f'{NOUS}/fond.jpg')]
        for f in sorted(os.listdir(dossier)):
            if f.endswith('.jpg') and not f.endswith(' nuit.jpg'):
                n = f[:-4]
                choix.append((n, f'{dossier}/{n} nuit.jpg' if self.nuit and os.path.exists(f'{dossier}/{n} nuit.jpg') else f'{dossier}/{f}'))
        vues = {c: Gtk.Image(width_request=150, height_request=84) for _, c in choix}
        def change(c): au_calme(lambda: lance('pixel-os', 'fonds', c), lambda _: Reglages.ici is self and self.va(self.page, garde=True))
        # Par famille ; ce que la liste ne connaît pas va avec la première.
        familles, par = [l.split('|') for l in lit(f'{dossier}/familles.txt').split('\n') if '|' in l], dict(choix)
        rangs = {}
        for f, n in familles:
            if n in par: rangs.setdefault(f, []).append(n)
        connus = {n for l in rangs.values() for n in l}
        premier = next(iter(rangs), '')
        rangs[premier] = [n for n in par if n not in connus] + rangs.get(premier, [])
        g = boite(True, 8)
        for f, l in rangs.items():
            if f: g.pack_start(classe(texte(f, 'nom'), 'famille'), False, False, 0)
            g.pack_start(self.tuiles([(par[n], n, vues[par[n]]) for n in l], actuel, change, 5), False, False, 0)
        def charge():  # hors de l'écran : les images sont grandes
            for c, v in vues.items():
                try: p = GdkPixbuf.Pixbuf.new_from_file_at_scale(c, 150, 84, False)
                except GLib.Error: continue
                GLib.idle_add(lambda v=v, p=p: v.get_parent() and v.set_from_pixbuf(p) and False)
        au_calme(charge)
        return self.bloc(nom, dit, g)

    # --- La recherche

    def cherche(self):
        q = simple(self.champ.get_text()).split()
        if not q:
            if self.champ.has_focus(): self.va(self.page); self.champ.grab_focus()
            return
        vide(self.droite)
        vus, corps = set(), boite(True, 8, texte('Résultats', 'grand'), margin=28)
        for p in self.toutes:
            for r in [p] + [r for _, g in p.groupes for r in g if not isinstance(r, P)]:
                nom, sous = (r.nom, r.sous) if r is p else (MOTS[self.style].get(r, RANGS[r][0]), RANGS[r][1])
                if nom in vus or not all(m in simple(f'{nom} {sous}') for m in q): continue
                if r is not p and self.rang(r) is None: continue
                vus.add(nom)
                ou = p.nom if r is not p else p.pere.nom if p.pere else ''
                corps.pack_start(classe(bouton(self.ligne(nom, ou, *((p.forme, p.teinte) if r is p else RANGS[r][2:4]), texte('›', 'titre')), lambda p=p: self.va(p), 'rang', nom=nom), 'carte'), False, False, 0)
        if not vus: corps.pack_start(texte('Rien trouvé. Essayez un mot plus simple, comme « son » ou « écran ».', 'note'), False, False, 0)
        self.droite.pack_start(corps, True, True, 0)
        self.droite.show_all()


def bascule(nom):
    if nom == 'infos':
        if Reglages.ici is None: Reglages.ici = Reglages(nom)
        else: Reglages.ici.va(next(p for p in Reglages.ici.toutes if p.cle == nom))
        Reglages.ici.present_with_time(Gdk.CURRENT_TIME)
    elif Reglages.ici is None: Reglages.ici = Reglages(); Reglages.ici.present()
    elif Reglages.ici.is_active(): Reglages.ici.destroy()
    else: Reglages.ici.present_with_time(Gdk.CURRENT_TIME)
