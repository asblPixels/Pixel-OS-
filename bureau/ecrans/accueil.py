"""L'accueil en tuiles, posé sur le bureau, et toutes les applications en plein écran."""
import datetime, os, unicodedata, importlib
from commun import CONFIG, NOUS, Ecran, Gdk, GdkPixbuf, Gio, GLib, Gtk, PIXSTYLE, boite, classe, couleur, famille, habillage, lit, sombre, texte
from logiciels import ENCRE, LOGICIELS, dessin, ouvre, ouvre_info, present, presents, tous

# Une tuile par besoin, dans l'ordre : logiciel, ce qu'on veut faire, taille d'origine
TUILES = [('internet', 'Aller sur Internet', 'grande'), ('plume', 'Écrire', 'grande'), ('photos', 'Photos', 'petite'), ('musique', 'Musique', 'petite'),
          ('courriel', 'Courriel', 'large'), ('eid', 'Mes démarches', 'grande'), ('fichiers', 'Mes fichiers', 'large'), ('imprimante', 'Imprimer', 'petite'),
          ('videos', 'Vidéos', 'petite'), ('aide', 'Aide', 'large'), ('logitheque', 'Ajouter un logiciel', 'large')]
TAILLES = {'petite': (1, 1), 'large': (2, 1), 'grande': (2, 2)}  # en colonnes et en rangées, sur six colonnes
ECART, HAUT, BAS = 14, 101, 74  # entre les tuiles ; la plus haute et la plus basse rangée
CASE = 114  # une icône du bureau, avec son nom
SANS, MEMOIRE = f'{CONFIG}/sans-tuiles', f'{CONFIG}/tuiles'

GROUPES = [('Écrire et créer', ('plume', 'tableur', 'presentation', 'scanner', 'imprimante')), ('Parler et s’informer', ('internet', 'courriel', 'eid', 'aide')),
           ('Se détendre', ('photos', 'musique', 'videos', 'camera')), ('L’ordinateur', ('fichiers', 'logitheque', 'reglages', 'calculatrice', 'capture'))]
# Les mêmes logiciels, sous le nom de leur paquet : à ne pas montrer deux fois
DOUBLES = {'pcmanfm-qt': 'fichiers', 'brave-browser': 'internet', 'thunderbird': 'courriel', 'plume': 'plume', 'lximage-qt': 'photos', 'vlc': 'videos', 'eid-viewer': 'eid',
           'libreoffice-calc': 'tableur', 'libreoffice-impress': 'presentation', 'system-config-printer': 'imprimante', 'simple-scan': 'scanner',
           'org.gnome.Cheese': 'camera', 'org.kde.kcalc': 'calculatrice', 'org.kde.discover': 'logitheque', 'lxqt-config': 'reglages', 'pixel-os-a-propos': 'aide'}

CSS = '''
.ecran.accueil {{ background-color: transparent; }}
.ecran.accueil.opaque {{ background-color: {creux}; }}
.accueil .salut, .accueil .question {{ color: {encre_fond}; text-shadow: 0 1px 4px {ombre_fond}; }}
.accueil.opaque .salut, .accueil.opaque .question {{ color: {encre}; text-shadow: none; }}
.accueil .salut {{ font-size: 40px; font-weight: 600; }}
.accueil .question {{ font-size: 20px; }}
.ecran.accueil button {{ background-color: {verre}; border: 3px solid transparent; border-radius: 20px; padding: 0; min-height: 0; min-width: 0; }}
.ecran.accueil button:hover {{ background-color: {fond}; }}
.accueil button label {{ font-weight: 600; font-size: 18px; }}
.accueil .petite label {{ font-size: 15px; }}
.accueil .grande label {{ font-size: 23px; }}
.ecran.accueil .premiere, .ecran.accueil .premiere:hover {{ background-color: {une}; }}
.accueil .premiere label {{ color: {encre_une}; }}
.ecran.accueil .champ {{ border-radius: 16px; padding: 0 16px; }}
.accueil .champ label {{ font-weight: 400; font-size: 17px; color: {doux}; }}
.ecran.accueil .arranger {{ border-radius: 12px; padding: 0 14px; }}
.accueil .arranger label {{ font-size: 15px; font-weight: 500; }}
.ecran.accueil .range .tuile {{ border: 3px dashed {fort}; }}
.ecran.accueil .range .premiere {{ border-color: {encre_une}; }}
.ecran.accueil .range .arranger {{ background-color: {plein}; }}
.accueil .range .arranger label {{ color: #FFFFFF; }}

.ecran.applis.peint {{ background-color: transparent; }}
.applis scrolledwindow, .applis viewport {{ background: none; border: 0; }}
.applis .carte {{ background-color: {verre}; border-radius: 26px; }}
.applis .carte .titre {{ font-size: 22px; }}
.ecran.applis .case {{ background: none; border: 0; padding: 8px 2px; border-radius: 16px; }}
.ecran.applis .case:hover, .ecran.applis .case:focus {{ background-color: {survol}; }}
.applis .case label {{ font-weight: 500; }}
.ecran.applis entry {{ min-height: 36px; font-size: 17px; }}
.ecran.applis.mac entry {{ background-color: rgba(20,30,38,0.6); border: 1px solid rgba(255,255,255,0.5); border-radius: 10px; caret-color: #FFFFFF; }}
.ecran.applis.mac entry, .ecran.applis.mac entry image, .ecran.applis.mac label {{ color: #FFFFFF; }}
.ecran.applis.mac .case:hover, .ecran.applis.mac .case:focus {{ background-color: rgba(255,255,255,0.18); }}
.ecran.applis.mac .case:focus {{ outline-color: #FFFFFF; }}
'''


def feuille(ecran):
    """Nos règles, aux couleurs de cet écran. La teinte du titre est celle des icônes du bureau, choisie pour le fond."""
    if feuille.ici is None:
        feuille.ici = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), feuille.ici, Gtk.STYLE_PROVIDER_PRIORITY_USER + 2)
    encre, ombre = '#E9EDF1', '#2A323C'
    mots = lit(f'{CONFIG}/bureau').split()
    if len(mots) == 2 and all(Gdk.RGBA().parse(m) for m in mots): encre, ombre = mots
    turquoise = couleur() == 'turquoise'
    feuille.ici.load_from_data(CSS.format(encre_fond=encre, ombre_fond=ombre, verre='rgba(24,33,40,0.93)' if ecran.nuit else 'rgba(255,255,255,0.92)',
                                          une='#00E0BB' if turquoise else ecran.teintes['plein'], encre_une='#06211C' if turquoise else '#FFFFFF', **ecran.teintes).encode())
    return encre, ombre


feuille.ici = None


def teinte(i, nuit): return '#4A5764' if nuit and LOGICIELS[i][2] == ENCRE else LOGICIELS[i][2]  # l'encre se perdrait dans le noir


def ecran_principal():
    e = Gdk.Display.get_default()
    return e.get_primary_monitor() or e.get_monitor(0)


# --- Les tuiles du bureau

def tailles():
    """Les tailles choisies. Une ligne abîmée est ignorée : sa tuile garde sa taille d'origine."""
    t = {i: taille for i, _, taille in TUILES}
    for ligne in lit(MEMOIRE).splitlines():
        i, _, taille = ligne.partition('=')
        if i in t and taille in TAILLES: t[i] = taille
    return t


def dossier_bureau(): return GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DESKTOP) or ''


def nombre_icones():
    try: return 2 + sum(not n.startswith('.') for n in os.listdir(dossier_bureau()))  # plus le dossier personnel et la corbeille
    except OSError: return 2


def place(ids, t):
    """Chaque tuile au premier endroit libre : ({tuile: (colonne, rangée)}, nombre de rangées)"""
    pris, ou = set(), {}
    for i in ids:
        l, h = TAILLES[t[i]]
        r = 0
        while i not in ou:
            for c in range(7 - l):
                cases = {(c + x, r + y) for x in range(l) for y in range(h)}
                if not cases & pris:
                    pris |= cases; ou[i] = (c, r)
                    break
            r += 1
    return ou, max((r for _, r in pris), default=-1) + 1


def sous_les_fenetres(f):
    """Comme une barre : sur tous les bureaux, jamais le clavier, et « afficher le bureau » ne la cache pas.
    Sous les fenêtres, mais au-dessus du fond d'écran, même quand on clique sur lui."""
    f.set_role('pixel-os-0')
    f.set_type_hint(Gdk.WindowTypeHint.DOCK)
    f.set_keep_below(True); f.stick()
    f.set_accept_focus(False)
    visuel = f.get_screen().get_rgba_visual()
    if visuel: f.set_visual(visuel)


def perce(fenetre, touchables):
    """Entre ces pièces, la souris touche le bureau : son menu et ses icônes restent à portée."""
    f = fenetre.get_window()
    if f is None: return
    import cairo
    zone = cairo.Region()
    for w in touchables:
        a = w.get_allocation()
        zone.union(cairo.RectangleInt(a.x, a.y, a.width, a.height))
    f.input_shape_combine_region(zone, 0, 0)


class Accueil(Ecran):
    def __init__(self, ids):
        super().__init__('Accueil')
        classe(self, 'accueil')
        sous_les_fenetres(self)
        self.ids, self.t, self.range = ids, tailles(), False
        g = ecran_principal().get_geometry()
        self.large = min(680, g.width // 2)
        self.libre = g.height - 64 - 142 - 92  # sous la barre, le titre et la recherche ; au-dessus du dock
        # À gauche, la place des icônes du bureau : une colonne, ou plus s'il en faut, sans aller jusqu'à Pix.
        voulues, place_ = -(-nombre_icones() // max(1, (g.height - 58) // CASE)), (g.width * 66 // 100 - self.large) // CASE
        self.move(g.x + 6 + CASE * max(1, min(voulues, place_)), g.y + 64)
        self.salut = texte('', 'salut')
        self.question = texte('', 'question')
        self.arranger = classe(Gtk.Button(valign=Gtk.Align.END, height_request=42), 'arranger')
        self.arranger.connect('clicked', lambda _: self.arrange(not self.range))
        tete = boite(False, 10, boite(True, 0, self.salut, self.question))
        tete.pack_end(self.arranger, False, False, 0)
        champ = classe(Gtk.Button(height_request=52), 'champ')
        champ.add(boite(False, 12, dessin('loupe', 24, self.teintes['fort'], epais=2), texte('Une photo, une lettre, un logiciel…')))
        champ.get_accessible().set_name('Chercher')
        champ.connect('clicked', lambda _: importlib.import_module('menus').bascule('recherche'))
        self.tuiles = Gtk.Grid(column_spacing=ECART, row_spacing=ECART, column_homogeneous=True, row_homogeneous=True, valign=Gtk.Align.START)
        self.tout = boite(True, ECART, tete, champ, self.tuiles, width_request=self.large, margin=4)
        self.add(self.tout)
        self.champ = champ
        self.connect('size-allocate', lambda *_: GLib.idle_add(lambda: perce(self, (self.arranger, self.champ, *self.tuiles.get_children()))))
        feuille(self)
        self.dis_bonjour(); self.compose(); self.arrange(False)
        self.show_all()

    def dis_bonjour(self):
        h = datetime.datetime.now().hour
        self.salut.set_text('Bonsoir !' if h >= 18 or h < 5 else 'Bonjour !')

    def rangees(self): return max(4, (self.libre + ECART) // (BAS + ECART))

    def compose(self):
        for w in self.tuiles.get_children(): w.destroy()
        ou, n = place(self.ids, self.t)
        haut = max(48, min(HAUT, (self.libre + ECART) // max(n, 1) - ECART))
        for i, nom, _ in TUILES:
            if i not in ou: continue
            l, h = TAILLES[self.t[i]]
            self.tuiles.attach(self.tuile(i, nom, self.t[i], haut), *ou[i], l, h)
        self.tuiles.show_all()

    def tuile(self, i, nom, taille, haut):
        une = i == 'internet'
        cote = int({'petite': 0.44, 'large': 0.55, 'grande': 0.8}[taille] * haut)
        l, h = TAILLES[taille]
        case = (self.large + ECART) // 6
        b = classe(Gtk.Button(width_request=case * l - ECART, height_request=(haut + ECART) * h - ECART), 'tuile', taille)
        if une: classe(b, 'premiere')
        turquoise = couleur() == 'turquoise'
        if une: image = dessin('globe', cote, *(('#00E0BB', '#06211C') if turquoise else (self.teintes['plein'], '#FFFFFF')))
        else: image = dessin(LOGICIELS[i][1], cote, fond=teinte(i, self.nuit))
        if taille == 'petite':
            dedans = boite(True, 5, image, texte(nom, centre=True, max_width_chars=9, lines=2, ellipsize=3), valign=Gtk.Align.CENTER)
        elif taille == 'large':
            dedans = boite(False, 14, image, texte(nom, max_width_chars=12, lines=2, ellipsize=3), margin_start=14, valign=Gtk.Align.CENTER)
        else:
            image.set_halign(Gtk.Align.START)
            dedans = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin=16)
            dedans.pack_start(image, False, False, 0)
            dedans.pack_end(texte(nom, max_width_chars=16, lines=2, ellipsize=3), False, False, 0)
        b.add(dedans)
        b.get_accessible().set_name(nom)
        b.connect('clicked', lambda _: self.change(i) if self.range else ouvre(i))
        return b

    def arrange(self, oui):
        self.range = oui
        self.arranger.set_label('Terminé' if oui else 'Arranger')
        self.question.set_text('Cliquez sur une tuile : elle change de taille.' if oui else 'Que voulez-vous faire ?')
        (classe(self.tout, 'range') if oui else self.tout.get_style_context().remove_class('range'))

    def change(self, i):
        """La taille suivante, si toutes les tuiles tiennent encore à l'écran."""
        noms = list(TAILLES)
        for pas in (1, 2):
            essai = dict(self.t, **{i: noms[(noms.index(self.t[i]) + pas) % 3]})
            if place(self.ids, essai)[1] <= self.rangees(): break
        else:
            self.question.set_text('Plus de place : cliquez d’abord sur une grande.')
            return
        self.t = essai
        try: GLib.file_set_contents(MEMOIRE, ''.join(f'{k}={v}\n' for k, v in self.t.items()).encode())  # écrit à côté, puis remplace
        except GLib.Error as e: print(f'Tuiles : {e.message}', flush=True)
        self.arrange(True)
        GLib.idle_add(self.compose)  # pas pendant le clic de la tuile qu'on remplace


ici = dict(fenetre=None, etat=None, attente=0, veille=None)


def actualise():
    """À appeler quand l'apparence, le thème, la couleur ou le fond change : ouvre, redessine ou ferme les tuiles."""
    if ici['veille'] is None: surveille()
    f = ici['fenetre']
    style = habillage()
    if style not in ('gnome', *PIXSTYLE) or os.path.exists(SANS):
        if f: f.destroy()
        ici.update(fenetre=None, etat=None)
        return
    g = ecran_principal().get_geometry()
    if style != 'gnome': g = ecran_principal().get_workarea()  # Pixstyle se place à côté du dock, qui change de bord
    ids = [i for i, _, _ in TUILES if present(i)]
    etat = (style, famille(), sombre(), couleur(), lit(f'{CONFIG}/bureau'), (g.x, g.y, g.width, g.height), ids, nombre_icones())
    if f and etat == ici['etat']: f.dis_bonjour()
    else:
        ici.update(fenetre=Accueil(ids) if style == 'gnome' else importlib.import_module('scene').Scene(nombre_icones()), etat=etat)
        if f: f.destroy()
    opaque()


def opaque():
    """Sans picom, pas de transparence : un fond uni au lieu d'un carré noir."""
    f = ici['fenetre']
    if f is None: return
    if f.get_screen().is_composited(): f.get_style_context().remove_class('opaque')
    else: classe(f, 'opaque')


def bientot(*_):
    """Un changement de thème touche plusieurs fichiers : on attend qu'il soit fini."""
    if ici['attente']: GLib.source_remove(ici['attente'])
    def fait(): ici['attente'] = 0; actualise()
    ici['attente'] = GLib.timeout_add(400, fait)


def surveille():
    os.makedirs(CONFIG, exist_ok=True)
    ici['veille'] = [Gio.File.new_for_path(d).monitor_directory(Gio.FileMonitorFlags.WATCH_MOVES, None) for d in (CONFIG, dossier_bureau()) if os.path.isdir(d)]
    for v in ici['veille']: v.connect('changed', bientot)
    e = Gdk.Screen.get_default()
    for signal in ('monitors-changed', 'size-changed'): e.connect(signal, bientot)
    ecran_principal().connect('notify::workarea', lambda *_: habillage() in PIXSTYLE and bientot())
    e.connect('composited-changed', lambda _: opaque())
    GLib.timeout_add_seconds(600, lambda: actualise() or True)  # bonjour devient bonsoir


# --- Toutes les applications

def simple(t): return ''.join(c for c in unicodedata.normalize('NFD', t.casefold().replace('’', "'")) if not unicodedata.combining(c))


def fond_flou():
    """Le fond d'écran, flouté d'avance ; aucun pour un fond personnel."""
    nom = 'fond.jpg'
    for ligne in lit(os.path.join(os.path.dirname(CONFIG), 'pcmanfm-qt/lxqt/settings.conf')).splitlines():
        if ligne.startswith('Wallpaper='): nom = os.path.basename(ligne[10:])
    try: return GdkPixbuf.Pixbuf.new_from_file(f'{NOUS}/fonds/flous/{nom}')
    except GLib.Error: return None


class Applis(Ecran):
    ici = None

    def __init__(self):
        super().__init__('Applications')
        classe(self, 'applis')
        self.set_role('pixel-os-0')
        self.mac = self.style == 'mac'
        g, zone = ecran_principal().get_geometry(), ecran_principal().get_workarea()
        self.colonnes, self.cote = (6, 88 if g.height >= 760 else 72) if self.mac else (5 if zone.width >= 1280 else 4, 84 if zone.width >= 1300 else 64)
        # Tout l'écran sans être « plein écran » : la barre et le dock restent visibles et utilisables.
        # À côté d'un dock posé à gauche ou à droite : le gestionnaire de fenêtres la pousserait hors de l'écran.
        self.set_size_request(zone.width, g.height)
        self.move(zone.x, g.y)
        # Pixstyle avec les beaux effets : picom floute le vrai bureau derrière le verre.
        flou = None if self.pix and lit(os.path.join(GLib.get_user_runtime_dir(), 'pixel-os-effets')) == 'riches' else fond_flou()
        if flou:
            e = max(g.width / flou.get_width(), g.height / flou.get_height())
            self.flou = flou.scale_simple(int(flou.get_width() * e) + 1, int(flou.get_height() * e) + 1, GdkPixbuf.InterpType.BILINEAR)
        else: self.flou = None
        if flou or self.mac: classe(self, 'peint'); self.connect('draw', self.peint)

        self.champ = Gtk.Entry(placeholder_text='Rechercher', halign=Gtk.Align.CENTER, width_request=300 if self.mac else 460, primary_icon_name='edit-find-symbolic')
        self.champ.get_accessible().set_name('Rechercher une application')
        self.champ.connect('changed', lambda _: self.remplit())
        self.champ.connect('activate', self.premiere)
        self.cases = self.liste()
        self.corps = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        cotes = (170 if self.mac else 90) * g.width // 1440
        self.corps.set_margin_start(cotes); self.corps.set_margin_end(cotes)
        self.rouleau = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        self.rouleau.add(self.corps)
        tout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=22, margin_top=zone.y - g.y + 24, margin_bottom=max(96, g.y + g.height - zone.y - zone.height + 12))
        tout.pack_start(self.champ, False, False, 0)
        tout.pack_start(self.rouleau, True, True, 0)
        self.add(tout)
        feuille(self)
        self.remplit()
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
        self.connect('button-press-event', lambda *_: self.destroy())  # un clic à côté des icônes
        self.connect('focus-out-event', lambda *_: self.destroy())
        self.connect('key-press-event', self.touche)
        self.connect('destroy', self.fini)
        self.show_all()
        self.champ.grab_focus()
        self.present_with_time(Gdk.CURRENT_TIME)

    def fini(self, _):
        if Applis.ici is self: Applis.ici = None

    def touche(self, _, e):
        if e.keyval == Gdk.KEY_Escape: self.destroy(); return True
        # Taper une lettre cherche, où que soit le clavier.
        if not self.champ.is_focus() and Gdk.keyval_to_unicode(e.keyval) > 32 and not e.state & (Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.MOD1_MASK):
            self.champ.grab_focus_without_selecting()

    def peint(self, _, c):
        if self.flou:
            Gdk.cairo_set_source_pixbuf(c, self.flou, 0, 0); c.paint()
            if self.mac: c.set_source_rgba(0.03, 0.05, 0.08, 0.2); c.paint()
        else: c.set_source_rgb(0.13, 0.16, 0.2); c.paint()

    def liste(self):
        """(identifiant ou None, mots cherchés, bouton, caché tant qu'on ne cherche pas)"""
        nos, cases = presents(), []
        for i in nos: cases.append((i, simple(f'{LOGICIELS[i][0]} {LOGICIELS[i][4]}'), self.case(LOGICIELS[i][0], dessin(LOGICIELS[i][1], self.cote, fond=teinte(i, self.nuit or self.mac)), lambda i=i: ouvre(i)), False))
        for nom, info in tous():
            f = (info.get_id() or '').removesuffix('.desktop')
            if DOUBLES.get(f) in nos: continue
            dessin_ = Gtk.Image.new_from_gicon(info.get_icon() or Gio.ThemedIcon.new('application-x-executable'), Gtk.IconSize.DIALOG)
            dessin_.set_pixel_size(self.cote)
            # Des réglages que l'on trouve déjà dans « Réglages »
            range_ = os.path.exists(f'{NOUS}/grille/applications/{f}.desktop')
            cases.append((None, simple(f'{nom} {info.get_description() or ""}'), self.case(nom, dessin_, lambda a=info: ouvre_info(a)), range_))
        return cases

    def case(self, nom, image, va):
        b = classe(Gtk.Button(valign=Gtk.Align.START), 'case')
        b.add(boite(True, 8, image, texte(nom, centre=True, max_width_chars=13, lines=2, ellipsize=3)))
        b.get_accessible().set_name(nom)
        def clic(_): self.destroy(); va()
        b.connect('clicked', clic)
        b.connect('focus-in-event', self.montre)
        return b

    def montre(self, b, _):
        """Au clavier, la liste défile jusqu'à l'icône choisie."""
        y = b.translate_coordinates(self.corps, 0, 0)
        if y: self.rouleau.get_vadjustment().clamp_page(y[1] - 8, y[1] + b.get_allocated_height() + 8)

    def grille(self, boutons, colonnes):
        g = Gtk.Grid(column_homogeneous=True, column_spacing=8, row_spacing=20 if self.mac else 6)
        for n, b in enumerate(boutons):
            if b.get_parent(): b.get_parent().remove(b)
            b.set_hexpand(True)
            g.attach(b, n % colonnes, n // colonnes, 1, 1)
        for n in range(len(boutons), colonnes): g.attach(Gtk.Box(hexpand=True), n, 0, 1, 1)  # une rangée incomplète garde ses colonnes
        return g

    def carte(self, titre, boutons, colonnes):
        return classe(boite(True, 14, texte(titre, 'titre'), self.grille(boutons, colonnes), margin=0), 'carte')

    def remplit(self):
        q = simple(self.champ.get_text().strip())
        trouve = [(i, b) for i, mots, b, cache in self.cases if (all(m in mots for m in q.split()) if q else not cache)]
        self.trouve = [b for _, b in trouve]
        nouveau = []
        if not trouve: nouveau.append(texte('Rien trouvé. Essayez un autre mot.', 'titre', centre=True, margin_top=60))
        elif self.mac: nouveau.append(self.grille(self.trouve, self.colonnes))
        elif q: nouveau.append(self.bord(self.carte('Résultats', self.trouve, 2 * self.colonnes)))
        else:
            par = {i: b for i, b in trouve if i}
            deux = Gtk.Grid(column_homogeneous=True, column_spacing=20, row_spacing=20)
            for n, (titre, ids) in enumerate(GROUPES):
                deux.attach(self.bord(self.carte(titre, [par[i] for i in ids if i in par], self.colonnes)), n % 2, n // 2, 1, 1)
            nouveau.append(deux)
            autres = [b for i, b in trouve if not i]
            if autres: nouveau.append(self.bord(self.carte('Autres', autres, 2 * self.colonnes)))
        for w in self.corps.get_children(): self.corps.remove(w)
        for w in nouveau: self.corps.pack_start(w, False, False, 0)
        self.corps.set_spacing(20)
        self.corps.show_all()

    @staticmethod
    def bord(carte):
        for enfant in carte.get_children(): enfant.set_margin_start(24); enfant.set_margin_end(24)
        carte.get_children()[0].set_margin_top(18); carte.get_children()[-1].set_margin_bottom(14)
        return carte

    def premiere(self, _):
        if self.champ.get_text().strip() and self.trouve: self.trouve[0].clicked()


def bascule(quoi):
    if quoi == 'applis':
        if Applis.ici: Applis.ici.destroy()
        else: Applis.ici = Applis()
        return
    # Montrer ou cacher les tuiles : le choix reste aux prochaines ouvertures de session.
    if ici['fenetre']: GLib.file_set_contents(SANS, b'')
    elif os.path.exists(SANS): os.remove(SANS)
    actualise()
