"""Propose chaque mise à jour, correction ou ajout, sans rien installer : à l'ouverture de session, puis une fois par jour tant qu'elle attend."""
import os, sys, time
from commun import Gio, GLib, Gtk, lit
from maj import ATTENTE, au_calme, derniere, essentiel, plume_ici, plus_recent, pose, prete, suivi, voir

NOTES = ('org.freedesktop.Notifications', '/org/freedesktop/Notifications', 'org.freedesktop.Notifications')
DEBUT, ENCORE, SANS_INTERNET, RAPPEL = 45, 2 * 3600, 600, 24 * 3600  # secondes
BOUTONS = ['pose', 'Mettre à jour', 'voir', 'Détails', 'tard', 'Plus tard']
TITRES = {'correction': 'Correction à installer', 'nouveautés': 'Nouveautés à installer', 'nouveautés et corrections': 'Nouveautés et corrections à installer'}
dits, numero = {}, 0  # quand chaque nouveauté a été proposée ; l'avis affiché
VERSION = '/opt/pixel-os/version'
version = lit(VERSION)
attend = ''  # ce que le panneau rapide affiche ; vide : rien de neuf


def a_dire(quoi):
    return time.time() - dits.get(quoi, 0) >= RAPPEL


def cherche():
    """(Internet répond ?, nouveauté, titre, phrase). Hors de l'écran : il attend le réseau."""
    v, prepare = derniere('Pixel-OS-'), prete()
    if not v and not prepare: return False, '', '', ''
    if not v or not plus_recent(v, prepare or lit(VERSION)) or v == lit(f'{ATTENTE}/refusee'): v = prepare
    if v:
        quoi = f'Pixel OS {v}'
        if not a_dire(quoi): return True, quoi, '', ''
        genre, titres = essentiel(v)
        suite = ['…'] if len(titres) > 3 else []
        return True, quoi, f'{TITRES.get(genre, "Mise à jour à installer")} : {quoi.replace(" ", "\u00a0")}', '\n'.join([f'• {t}' for t in titres[:3]] + suite + ['Sans redémarrer. Vos fichiers ne changent pas.'])
    ici, neuf = plume_ici(), derniere('Plume')
    if ici and neuf and plus_recent(neuf, ici): return True, f'Plume {neuf}', f'Mise à jour à installer : Plume {neuf}', 'Vos documents ne changent pas.'
    return True, '', '', ''


def trouve(r):
    global attend
    joint, quoi, titre, phrase = r
    if joint:
        attend = quoi and f'{quoi} est disponible'
        if not quoi: ferme()  # installée entre-temps : l'avis n'a plus lieu d'être
    if titre and a_dire(quoi) and not suivi.occupe: montre(quoi, titre, phrase)
    GLib.timeout_add_seconds(ENCORE if joint else SANS_INTERNET, lance)


def montre(quoi, titre, phrase):
    global numero
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION)
        # Délai 0 : l'avis reste jusqu'à un clic. Un nouveau remplace l'ancien.
        numero = bus.call_sync(*NOTES, 'Notify', GLib.Variant('(susssasa{sv}i)', ('Pixel OS', numero, 'system-software-update', titre, GLib.markup_escape_text(phrase), BOUTONS, {}, 0)),
                               None, Gio.DBusCallFlags.NONE, 5000, None).unpack()[0]
    except GLib.Error as e: return print(f'Avis de mise à jour : {e.message}', flush=True)  # réessayé au prochain passage
    dits[quoi] = time.time()


def ferme():
    global numero
    if numero: Gio.bus_get_sync(Gio.BusType.SESSION).call(*NOTES, 'CloseNotification', GLib.Variant('(u)', (numero,)), None, Gio.DBusCallFlags.NONE, -1, None, None)
    numero = 0


def clic(_bus, _qui, _chemin, _interface, _signal, arguments):
    n, geste = arguments.unpack()
    if not numero or n != numero: return
    ferme()
    if geste == 'pose': pose()
    elif geste != 'tard': voir()


def lance():
    au_calme(cherche, trouve)
    return False


def rafraichit():
    """Une nouvelle version vient d'être posée : la barre, le dock et les effets se relancent, puis ce service, dès que ses fenêtres sont fermées."""
    Gio.Subprocess.new(['pixel-os', 'rafraichis'], Gio.SubprocessFlags.STDOUT_SILENCE | Gio.SubprocessFlags.STDERR_SILENCE).wait_async(None, lambda *_: GLib.timeout_add_seconds(2, renait))
    return False


def renait():
    if suivi.occupe or any(f.get_visible() and 'accueil' not in f.get_style_context().list_classes() for f in Gtk.Window.list_toplevels()): return True
    os.execv(sys.executable, [sys.executable, '-I', *sys.argv])


def pose_vue(*_):
    global version
    v = lit(VERSION)
    if v and v != version:
        version = v
        ferme()
        GLib.timeout_add_seconds(1, rafraichit)
    return True


def commence():
    GLib.timeout_add_seconds(5, pose_vue)  # le dossier entier est remplacé : le surveiller par son nom est plus sûr qu'un moniteur
    Gio.bus_get_sync(Gio.BusType.SESSION).signal_subscribe(NOTES[0], NOTES[2], 'ActionInvoked', NOTES[1], None, Gio.DBusSignalFlags.NONE, clic)
    GLib.timeout_add_seconds(DEBUT, lance)
