"""Les écrans de Pixel OS, à la forme du thème en cours.
pixel-os-ecran service (à l'ouverture de session) | sudo (la question de sudo)"""
import os, signal, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import GLib, Gtk
import mot_de_passe

GLib.set_prgname('pixel-os-ecran')
if not Gtk.init_check(sys.argv)[0]: sys.exit('Pas d’écran.')
quoi = sys.argv[1] if len(sys.argv) > 1 else ''
if quoi == 'sudo': sys.exit(mot_de_passe.demande_sudo())
if quoi != 'service': sys.exit(__doc__)
GLib.unix_signal_add(GLib.PRIORITY_HIGH, signal.SIGTERM, Gtk.main_quit)
agent = mot_de_passe.Agent()
Gtk.main()
