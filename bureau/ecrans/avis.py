"""Prévient quand une mise à jour est prête, sans rien installer et sans insister : une fois par ouverture de session et par nouveauté."""
import os, sys
from commun import Gio, GLib, Gtk, lit
from maj import ATTENTE, au_calme, derniere, plume_ici, plus_recent, prete, suivi, voir

NOTES = ('org.freedesktop.Notifications', '/org/freedesktop/Notifications', 'org.freedesktop.Notifications')
DEBUT, ENCORE, SANS_INTERNET = 45, 2 * 3600, 600  # secondes
dits, numeros = set(), set()
VERSION = '/opt/pixel-os/version'
version = lit(VERSION)
attend = ''  # ce que le panneau rapide affiche ; vide : rien de neuf


def cherche():
    """(Internet répond ?, titre, phrase). Hors de l'écran : il attend le réseau."""
    v = derniere('Pixel-OS-')
    pose = prete()
    if pose: return True, f'Pixel OS {pose} est prêt', 'Il s’applique en une minute, sans redémarrer.'
    if not v: return False, '', ''
    if plus_recent(v, lit('/opt/pixel-os/version')) and v != lit(f'{ATTENTE}/refusee'):
        return True, f'Pixel OS {v} est disponible', 'Vos fichiers ne changent pas.'
    ici, neuf = plume_ici(), derniere('Plume')
    if ici and neuf and plus_recent(neuf, ici): return True, f'Plume {neuf} est disponible', 'Vos documents ne changent pas.'
    return True, '', ''


def trouve(r):
    global attend
    joint, titre, phrase = r
    if joint: attend = titre
    if titre and titre not in dits: montre(titre, phrase)
    GLib.timeout_add_seconds(ENCORE if joint else SANS_INTERNET, lance)


def montre(titre, phrase):
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION)
        n = bus.call_sync(*NOTES, 'Notify', GLib.Variant('(susssasa{sv}i)', ('Pixel OS', 0, 'system-software-update', titre, phrase, ['voir', 'Voir'], {}, 0)),
                          None, Gio.DBusCallFlags.NONE, 5000, None).unpack()[0]
    except GLib.Error as e: return print(f'Avis de mise à jour : {e.message}', flush=True)  # réessayé au prochain passage
    dits.add(titre)
    numeros.add(n)


def clic(bus, _qui, _chemin, _interface, _signal, arguments):
    n = arguments.unpack()[0]
    if n not in numeros: return
    numeros.discard(n)
    bus.call(*NOTES, 'CloseNotification', GLib.Variant('(u)', (n,)), None, Gio.DBusCallFlags.NONE, -1, None, None)
    voir()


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
        GLib.timeout_add_seconds(1, rafraichit)
    return True


def commence():
    GLib.timeout_add_seconds(5, pose_vue)  # le dossier entier est remplacé : le surveiller par son nom est plus sûr qu'un moniteur
    Gio.bus_get_sync(Gio.BusType.SESSION).signal_subscribe(NOTES[0], NOTES[2], 'ActionInvoked', NOTES[1], None, Gio.DBusSignalFlags.NONE, clic)
    GLib.timeout_add_seconds(DEBUT, lance)
