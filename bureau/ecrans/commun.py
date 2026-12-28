"""Ce que partagent les écrans de Pixel OS : l'apparence choisie, ses couleurs et ses formes."""
import os
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk

NOUS = '/usr/share/pixel-os'
CONFIG = os.path.join(GLib.get_user_config_dir(), 'pixel-os')

CLAIR = dict(fond='#FFFFFF', creux='#F1F4F6', trait='#D5DCE2', encre='#1F2730', doux='#55606B', survol='rgba(31,39,48,0.09)', bouton='#E3E8EC')
SOMBRE = dict(fond='#1B2129', creux='#252D37', trait='#39434F', encre='#EEF2F5', doux='#AAB5C0', survol='rgba(255,255,255,0.11)', bouton='#39434F')
# Couleur au choix de la personne : (texte et traits en clair, en sombre, fond plein sous du texte blanc, son survol, choix en clair, en sombre)
COULEURS = {
    'turquoise': ('#0E7665', '#2FD3B8', '#0D6B5C', '#128371', '#CFEDE6', '#17493F'),
    'bleu': ('#1F5FA8', '#7DB5F5', '#1C5596', '#2468B5', '#D3E4F7', '#1D3F63'),
    'violet': ('#6B3FA0', '#C3A1F0', '#613891', '#7647AE', '#E6DAF5', '#432C62'),
    'rose': ('#A82C68', '#F59AC2', '#98275E', '#B5336F', '#F8DAE7', '#5E2341'),
    'rouge': ('#A8303A', '#FF9AA2', '#982B34', '#B53842', '#F8DADD', '#5E262C'),
    'orange': ('#94500F', '#F5B26B', '#864809', '#A05612', '#F8E3CC', '#55350F'),
    'vert': ('#2F7031', '#8FD492', '#2A652C', '#357C37', '#D8EDD9', '#234A25'),
    'gris': ('#4A5868', '#B9C6D3', '#435060', '#526173', '#DFE4EA', '#3A4552'),
}
# Rayon des fenêtres et des boutons. Le premier est posé par picom (voir corner-radius-rules).
FORMES = {'gnome': (24, 14), 'windows': (0, 0), 'windows11': (10, 6), 'mac': (26, 12)}

CSS = '''
.ecran {{ background-color: {fond}; background-image: none; }}
.ecran * {{ font-family: "Exo 2"; color: {encre}; text-shadow: none; -gtk-icon-shadow: none; }}
.ecran label {{ font-size: 15px; }}
.ecran .titre {{ font-size: 20px; font-weight: 600; }}
.ecran .nom {{ font-weight: 600; }}
.ecran .note {{ font-size: 13px; color: {doux}; }}
.ecran .alerte {{ font-weight: 600; color: {alerte}; }}
.ecran .creux {{ background-color: {creux}; }}
.ecran .bandeau {{ background-color: {plein_survol}; }}
.ecran .bandeau label {{ color: #FFFFFF; }}
.ecran entry {{ background-image: none; background-color: {fond}; border: 2px solid {doux}; border-radius: {rayon}px; box-shadow: none; padding: 6px 12px; min-height: 30px; font-size: 16px; caret-color: {encre}; }}
.ecran entry:focus {{ border-color: {fort}; }}
.ecran button {{ background-image: none; background-color: {bouton}; border: 2px solid transparent; border-radius: {rayon}px; box-shadow: none; padding: 7px 18px; min-height: 26px; }}
.ecran button:hover {{ border-color: {doux}; }}
.ecran button:focus {{ outline: 2px solid {fort}; outline-offset: 2px; }}
.ecran button.principal {{ background-color: {plein}; }}
.ecran button.principal label {{ color: #FFFFFF; font-weight: 600; }}
.ecran button.principal:hover {{ background-color: {plein_survol}; }}
.ecran button:disabled {{ opacity: 0.55; }}
'''


def lit(chemin, defaut=''):
    try:
        with open(chemin, encoding='utf-8') as f: return f.read().strip()
    except (OSError, ValueError): return defaut  # absent ou abîmé


def apparence():
    a = lit(f'{CONFIG}/apparence', 'gnome')
    return a if a in FORMES else 'gnome'


def couleur():
    c = lit(f'{CONFIG}/couleur', 'turquoise')
    return c if c in COULEURS else 'turquoise'


def sombre(): return lit(f'{CONFIG}/theme') == 'sombre'


def classe(w, *noms):
    for n in noms: w.get_style_context().add_class(n)
    return w


def texte(t, *classes, centre=False, **k):
    """Toujours du texte simple : un message venu d'un programme ne peut pas y glisser de mise en forme."""
    return classe(Gtk.Label(label=t, xalign=0.5 if centre else 0, wrap=True, justify=Gtk.Justification.CENTER if centre else Gtk.Justification.LEFT, **k), *classes)


def boite(vertical, espace, *enfants, **k):
    b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL, spacing=espace, **k)
    for e in enfants: b.pack_start(e, False, False, 0)
    return b


def image(chemin, haut):
    try: return Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(chemin, -1, haut, True))
    except GLib.Error: return Gtk.Image()


class Ecran(Gtk.Window):
    """Une fenêtre sans barre de titre, à la forme et aux couleurs du thème en cours."""
    feuille = None

    def __init__(self, titre, **k):
        self.style, self.nuit = apparence(), sombre()
        coin, rayon = FORMES[self.style]
        super().__init__(title=titre, decorated=False, resizable=False, icon_name='start-here', skip_taskbar_hint=True, role=f'pixel-os-{coin}', **k)
        classe(self, 'ecran', self.style)
        if Ecran.feuille is None:
            Ecran.feuille = Gtk.CssProvider()
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), Ecran.feuille, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
        clair, nuit, plein, survole, choisi, choisi_nuit = COULEURS[couleur()]
        self.teintes = dict(SOMBRE if self.nuit else CLAIR, fort=nuit if self.nuit else clair, choisi=choisi_nuit if self.nuit else choisi, plein=plein, plein_survol=survole)
        Ecran.feuille.load_from_data(CSS.format(rayon=rayon, alerte='#FF8A93' if self.nuit else '#B4232F', **self.teintes).encode())
