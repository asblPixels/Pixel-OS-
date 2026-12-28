"""Les écrans de Pixel OS, à la forme du thème en cours.
pixel-os-ecran service (à l'ouverture de session) | sudo (la question de sudo) | NOM (ouvre un écran, le referme s'il est ouvert)
Noms : demarrer, recherche, centre, accueil, applis, maj"""
import atexit, importlib, os, signal, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import Gio, GLib, Gtk

# Chaque module donne une fonction bascule(nom) : ouvre l'écran, ou le referme.
ECRANS = {'demarrer': 'menus', 'recherche': 'menus', 'centre': 'centre', 'accueil': 'accueil', 'applis': 'accueil', 'maj': 'maj'}
NOM, CHEMIN = 'be.asblpixels.PixelOS.Ecran', '/be/asblpixels/PixelOS/Ecran'
INTERFACE = f'<node><interface name="{NOM}"><method name="Bascule"><arg type="s" direction="in"/></method></interface></node>'


def bascule(quoi):
    if quoi in ECRANS: importlib.import_module(ECRANS[quoi]).bascule(quoi)


def appel(_bus, _qui, _chemin, _interface, _methode, arguments, reponse):
    reponse.return_value(None)
    bascule(arguments.unpack()[0])


GLib.set_prgname('pixel-os-ecran')
quoi = sys.argv[1] if len(sys.argv) > 1 else ''
if quoi not in ('service', 'sudo', *ECRANS): sys.exit(__doc__)
if quoi in ECRANS:  # le service, déjà prêt, répond plus vite
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION)
        bus.call_sync(NOM, CHEMIN, NOM, 'Bascule', GLib.Variant('(s)', (quoi,)), None, Gio.DBusCallFlags.NO_AUTO_START, 3000, None)
        sys.exit()
    except GLib.Error: pass
if not Gtk.init_check(sys.argv)[0]: sys.exit('Pas d’écran.')
if quoi == 'sudo':
    import mot_de_passe
    sys.exit(mot_de_passe.demande_sudo())
if quoi == 'service':
    GLib.unix_signal_add(GLib.PRIORITY_HIGH, signal.SIGTERM, Gtk.main_quit)
    bus = Gio.bus_get_sync(Gio.BusType.SESSION)
    bus.register_object(CHEMIN, Gio.DBusNodeInfo.new_for_xml(INTERFACE).interfaces[0], appel, None, None)
    Gio.bus_own_name_on_connection(bus, NOM, Gio.BusNameOwnerFlags.NONE, None, None)
    try:
        import mot_de_passe
        agent = mot_de_passe.Agent()
    except Exception as e:  # les menus restent, et la fenêtre de LXQt demande le mot de passe
        print(f'Demande de mot de passe : {e}', file=sys.stderr, flush=True)
        secours = subprocess.Popen(['lxqt-policykit-agent'])
        atexit.register(secours.terminate)
    GLib.idle_add(lambda: importlib.import_module('accueil').actualise())  # les tuiles du bureau, si l'apparence en a
else:  # sans service : cet écran seul, jusqu'à ce qu'on le ferme
    bascule(quoi)
    GLib.timeout_add(500, lambda: any(f.get_visible() for f in Gtk.Window.list_toplevels()) or Gtk.main_quit())
Gtk.main()
