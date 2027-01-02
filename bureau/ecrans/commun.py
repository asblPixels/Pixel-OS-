"""Ce que partagent les écrans de Pixel OS : l'apparence choisie, ses couleurs et ses formes."""
import os, time
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, GObject, Gtk
from couleurs import COULEURS

NOUS = '/usr/share/pixel-os'
CONFIG = os.path.join(GLib.get_user_config_dir(), 'pixel-os')

CLAIR = dict(fond='#FFFFFF', creux='#F1F4F6', trait='#D5DCE2', encre='#1F2730', doux='#55606B', survol='rgba(31,39,48,0.09)', bouton='#E3E8EC')
SOMBRE = dict(fond='#1B2129', creux='#252D37', trait='#39434F', encre='#EEF2F5', doux='#AAB5C0', survol='rgba(255,255,255,0.11)', bouton='#39434F')
# Rayon des fenêtres et des boutons. Le premier est posé par picom (voir corner-radius-rules).
# Pixstyle : trois habillages de verre. Mêmes menus et mêmes mots que Pixel OS ('gnome'), en plus fin.
PIXSTYLE = ('givre', 'obsidienne', 'prisme')
SCENES = (*PIXSTYLE, 'windows11')  # l'accueil posé sur le bureau
FORMES = {'gnome': (24, 14), 'windows': (0, 0), 'windows11': (10, 6), 'mac': (26, 12)}

CSS = '''
.ecran {{ background-color: {fond}; background-image: none; }}
.ecran * {{ font-family: "{police}"; color: {encre}; text-shadow: none; -gtk-icon-shadow: none; }}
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

# Par-dessus ce que picom floute. Ces voiles gardent un contraste de 4,5 même devant une fenêtre toute noire ou toute blanche.
VERRE_CLAIR = dict(voile='rgba(243,246,248,0.78)', carte='rgba(255,255,255,0.55)', doux='#37424D', bord='rgba(255,255,255,0.55)')
VERRE_SOMBRE = dict(voile='rgba(24,30,38,0.78)', carte='rgba(57,67,79,0.45)', doux='#D3DBE3', bord='rgba(255,255,255,0.14)')
CSS_VERRE = '''
.ecran.verre {{ background-color: {voile}; border-radius: {coin}px; box-shadow: inset 0 0 0 1px {bord}; }}
.ecran.verre.applis {{ border-radius: 0; box-shadow: none; }}
.ecran.verre.applis.peint {{ background-color: transparent; }}
.ecran.verre .carte {{ background-color: {carte}; }}
.ecran.verre .note, .ecran.verre .lettre, .ecran.verre .invite {{ color: {doux}; }}
'''

# Pixstyle : des voiles plus légers, des traits plus fins. Le contraste reste d'au moins 4,5 devant du noir comme du blanc.
PIX_CLAIR = dict(voile='rgba(246,249,251,0.68)', carte='rgba(255,255,255,0.46)', doux='#2A3742', bord='rgba(255,255,255,0.85)')
PIX_SOMBRE = dict(voile='rgba(13,18,25,0.68)', carte='rgba(255,255,255,0.09)', doux='#D9E1E8', bord='rgba(255,255,255,0.20)')
CSS_PIX = '''
.ecran.pixstyle .titre, .ecran.pixstyle label.grand {{ font-weight: 400; letter-spacing: -0.3px; }}
.ecran.pixstyle .nom, .ecran.pixstyle button.principal label, .ecran.pixstyle label.groupe {{ font-weight: 500; }}
.ecran.pixstyle button, .ecran.pixstyle entry {{ border-width: 1px; }}
.ecran.pixstyle button {{ transition: background-color 120ms ease-out, border-color 120ms ease-out; }}
.ecran.pixstyle.verre entry {{ background-color: {carte}; border-color: {bord}; }}
.ecran.pixstyle.verre .grande entry {{ background-color: transparent; border-color: transparent; }}
.ecran.pixstyle.verre .bascule:not(.oui) {{ background-color: {carte}; }}
.ecran.pixstyle.verre.reg {{ border-radius: 0; box-shadow: none; }}
.ecran.pixstyle.verre.reg .cote {{ background-color: transparent; }}
'''


def lit(chemin, defaut=''):
    try:
        with open(chemin, encoding='utf-8') as f: return f.read().strip()
    except (OSError, ValueError): return defaut  # absent ou abîmé


def apparence():
    a = lit(f'{CONFIG}/apparence', 'gnome')
    return a if a in FORMES else 'gnome'


def habillage():
    """Comme apparence(), mais distingue les trois habillages Pixstyle."""
    a = lit(f'{CONFIG}/apparence')
    return a if a in PIXSTYLE else apparence()


def famille():
    """Le style des icônes : celui choisi par la personne, sinon celui de l'habillage."""
    f = lit(f'{CONFIG}/icones')
    return f if f in ('pix', 'windows', 'mac') else {'windows': 'windows', 'windows11': 'windows', 'mac': 'mac'}.get(apparence(), 'pix')


def joue(nom):
    """Un petit son de verre, avec Pixstyle seulement. Un geste n'en fait qu'un."""
    if habillage() not in PIXSTYLE or lit(f'{CONFIG}/sons') == 'non' or time.monotonic() - joue.dernier < 0.15: return
    joue.dernier = time.monotonic()
    try: GLib.spawn_async(['pw-play', '--volume=0.5', f'{NOUS}/sons/{nom}.wav'], flags=GLib.SpawnFlags.SEARCH_PATH | GLib.SpawnFlags.STDOUT_TO_DEV_NULL | GLib.SpawnFlags.STDERR_TO_DEV_NULL)
    except GLib.Error: pass  # pas de son sur ce PC


joue.dernier = 0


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
    # Translucides quand les effets sont riches. Les autres restent opaques, dont le mot de passe et les mises à jour.
    VERRE = {'menu', 'centre', 'applis'}
    SONORES = VERRE | {'reg', 'maj'}

    def __init__(self, titre, **k):
        self.style, self.nuit = apparence(), sombre()
        coin, rayon = FORMES[self.style]
        super().__init__(title=titre, decorated=False, resizable=False, icon_name='start-here', skip_taskbar_hint=True, role=f'pixel-os-{coin}', **k)
        classe(self, 'ecran', self.style)
        self.pix = habillage() in PIXSTYLE
        if self.pix: classe(self, 'pixstyle')
        self.connect('map', lambda _: self.sonne('ouverture'))
        self.connect('destroy', lambda _: self.sonne('fermeture'))
        if Ecran.feuille is None:
            Ecran.feuille, Ecran.feuille_verre = Gtk.CssProvider(), Gtk.CssProvider()
            Gtk.Button()  # GTK ne connaît le signal « clicked » qu'après un premier bouton
            GObject.add_emission_hook(Gtk.Button, 'clicked', lambda *_: joue('clic') or True)
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), Ecran.feuille, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), Ecran.feuille_verre, Gtk.STYLE_PROVIDER_PRIORITY_USER + 3)  # après celles de chaque écran
        clair, nuit, plein, survole, choisi, choisi_nuit = COULEURS[couleur()]
        self.teintes = dict(SOMBRE if self.nuit else CLAIR, fort=nuit if self.nuit else clair, choisi=choisi_nuit if self.nuit else choisi, plein=plein, plein_survol=survole)
        self.carres = (self.teintes['fort'], self.teintes['trait']) if habillage() == 'gnome' else None  # les curseurs en petits carrés
        Ecran.feuille.load_from_data(CSS.format(rayon=rayon, police='Geist' if self.pix else 'Exo 2', alerte='#FF8A93' if self.nuit else '#B4232F', **self.teintes).encode())
        voiles = (PIX_SOMBRE if self.nuit else PIX_CLAIR) if self.pix else VERRE_SOMBRE if self.nuit else VERRE_CLAIR
        Ecran.feuille_verre.load_from_data(((CSS_VERRE + CSS_PIX) if self.pix else CSS_VERRE).format(coin=coin, **voiles).encode())

    def sonne(self, nom):
        if self.SONORES & set(self.get_style_context().list_classes()): joue(nom)

    def do_realize(self):
        """La transparence se décide ici : après, une fenêtre ne peut plus la recevoir."""
        visuel, classes = self.get_screen().get_rgba_visual(), set(self.get_style_context().list_classes())
        if visuel and (self.VERRE | ({'reg'} if self.pix else set())) & classes and lit(os.path.join(GLib.get_user_runtime_dir(), 'pixel-os-effets')) == 'riches':
            if 'peint' not in classes: self.set_visual(visuel)  # celle-là peint déjà un fond flou : inutile de flouter dessous
            self.connect('composited-changed', lambda _: self.verre())
            self.verre()
        Gtk.Window.do_realize(self)

    def verre(self):
        """Sans picom, un fond plein au lieu d'un fond noir."""
        c = self.get_style_context()
        (c.add_class if self.get_screen().is_composited() else c.remove_class)('verre')
