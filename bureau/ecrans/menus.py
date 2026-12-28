"""Le menu Démarrer façon Windows 10 et Windows 11, et la recherche (façon Mac et Pixel OS : une barre au centre)."""
import importlib, os, re, time, unicodedata
import gi
gi.require_version('GdkX11', '3.0')
from gi.repository import GdkX11
from commun import FORMES, NOUS, Ecran, Gdk, Gio, GLib, Gtk, apparence, boite, classe, texte
from logiciels import ENCRE, GRIS, LOGICIELS, dessin, ouvre, ouvre_info, presents, signe, tous

# Les lanceurs du système que nos 17 logiciels et « Mises à jour » remplacent : les montrer aussi ferait des doublons.
DOUBLES = {f'{i}.desktop' for i in (
    'brave-browser', 'com.brave.Browser', 'thunderbird', 'pcmanfm-qt', 'plume', 'lximage-qt', 'vlc', 'eid-viewer', 'libreoffice-calc', 'libreoffice-impress',
    'system-config-printer', 'simple-scan', 'org.gnome.SimpleScan', 'org.gnome.Cheese', 'org.kde.kcalc', 'org.kde.discover', 'pixel-os-a-propos', 'lxqt-config', 'pixel-os-maj')}
TUILES = {'Tous les jours': ('internet', 'courriel', 'photos', 'plume', 'fichiers'),
          'Maison et démarches': ('eid', 'imprimante', 'musique', 'videos', 'logitheque')}
LARGES = {'plume', 'eid'}
DOSSIERS = (('Documents', 'doc', GLib.UserDirectory.DIRECTORY_DOCUMENTS, 'papiers fichiers'), ('Images', 'photo', GLib.UserDirectory.DIRECTORY_PICTURES, 'photos'),
            ('Musique', 'note', GLib.UserDirectory.DIRECTORY_MUSIC, 'chansons'), ('Vidéos', 'video', GLib.UserDirectory.DIRECTORY_VIDEOS, 'films'),
            ('Téléchargements', 'dossier', GLib.UserDirectory.DIRECTORY_DOWNLOAD, 'reçus internet'), ('Bureau', 'dossier', GLib.UserDirectory.DIRECTORY_DESKTOP, 'écran'))
ARRETS = (('Verrouiller', 'cadenas', '--lockscreen'), ('Mettre en veille', 'lune', '--suspend'), ('Redémarrer', 'boucle', '--reboot'),
          ('Arrêter', 'marche', '--shutdown'), ('Fermer la session', 'sortie', '--logout'))

CSS = '''
.menu {{ background-color: {creux}; }}
.menu scrolledwindow, .menu viewport, .menu stack {{ background: none; border: none; }}
.menu scrollbar, .menu scrollbar trough {{ background: none; border: none; }}
.menu scrollbar slider {{ background-color: {doux}; border: 3px solid transparent; border-radius: {rayon}px; min-width: 6px; min-height: 40px; }}
.menu button.ligne {{ background-color: transparent; border: none; padding: 0 10px; min-height: 40px; }}
.menu button.ligne:hover {{ background-color: {survol}; }}
.menu button.ligne:focus, .menu button.tuile:focus {{ outline: 2px solid {fort}; outline-offset: -2px; }}
.menu .saisit button.ligne.premier {{ background-color: {choisi}; }}
.menu button.rail {{ padding: 0; min-width: 48px; min-height: 48px; }}
.menu button.case {{ padding: 8px 2px; }}
.menu button.case label {{ font-size: 13px; }}
.menu button.tuile {{ border: none; padding: 0; }}
.menu button.tuile label {{ color: #FFFFFF; font-size: 13px; font-weight: 500; }}
.menu button.tuile:hover {{ box-shadow: inset 0 0 0 2px {doux}; }}
.menu button.tuile:focus {{ outline-color: #FFFFFF; outline-offset: -5px; }}
.menu .lettre {{ font-weight: 600; color: {doux}; }}
.menu .pied {{ border-top: 1px solid {trait}; background-color: {survol}; }}
.menu .traits {{ border-top: 1px solid {trait}; padding: 8px; }}
.menu popover {{ background-color: {fond}; border: 1px solid {trait}; border-radius: {coin}px; padding: 6px 0; box-shadow: none; }}
.menu .invite {{ color: {doux}; font-size: 16px; }}
.menu .grande .invite {{ font-size: 24px; font-weight: 300; }}
.menu .grande entry {{ background: none; border: none; font-size: 24px; font-weight: 300; min-height: 60px; padding: 0 8px; }}
'''


def plat(t):
    """Sans accents ni majuscules, pour chercher et classer."""
    t = unicodedata.normalize('NFKD', t.replace('œ', 'oe').replace('Œ', 'oe').casefold())
    return ' '.join(re.findall(r'[^\W_]+', ''.join(c for c in t if not unicodedata.combining(c))))


def sans(w, nom): w.get_style_context().remove_class(nom)


class Chose:
    """Ce qu'un menu montre et ouvre. vue(taille) donne son image."""
    def __init__(self, nom, genre, mots, vue, ouvre, liste=True):
        self.nom, self.genre, self.vue, self.ouvre, self.liste = nom, genre, vue, ouvre, liste
        self.cle, self.mots = plat(nom), plat(mots).split()

    def rang(self, q):
        """0 = le nom commence ainsi, puis de moins en moins proche ; None = rien à voir."""
        if self.cle.startswith(q): return 0
        voulus, noms = q.split(), self.cle.split()
        for r, ou in ((1, noms), (2, noms + self.mots)):
            if all(any(m.startswith(v) for m in ou) for v in voulus): return r
        return 3 if q in self.cle else None


def ouvre_uri(uri):
    try: Gio.AppInfo.launch_default_for_uri(uri, None)
    except GLib.Error as e: print(f'{uri} : {e.message}', flush=True)


def du_theme(info):
    return lambda taille: Gtk.Image(gicon=info or Gio.ThemedIcon.new('application-x-executable'), pixel_size=taille)


def dossier(d):
    """Un dossier personnel, ou None : le système répond parfois « dossier personnel » quand il manque."""
    chemin = GLib.get_user_special_dir(d)
    return chemin if chemin and chemin != GLib.get_home_dir() and os.path.isdir(chemin) else None


def recents(combien):
    """Les derniers documents ouverts, s'ils existent encore et si un logiciel sait les ouvrir."""
    trouves = []
    for d in sorted(Gtk.RecentManager.get_default().get_items(), key=lambda d: d.get_modified(), reverse=True):
        if len(trouves) == combien: break
        genre = d.get_mime_type()
        if not d.is_local() or d.get_private_hint() or genre == 'inode/directory' or not d.exists(): continue
        if Gio.AppInfo.get_default_for_type(genre, False) is None: continue
        uri = d.get_uri()
        c = Chose(d.get_display_name(), 'Document', '', du_theme(Gio.content_type_get_icon(genre)), lambda u=uri: ouvre_uri(u))
        c.ou = os.path.basename(os.path.dirname(GLib.filename_from_uri(uri)[0]))
        trouves.append(c)
    return trouves


def lance(option): GLib.spawn_async(['lxqt-leave', option], flags=GLib.SpawnFlags.SEARCH_PATH)


def veille_possible():
    try:
        r = Gio.bus_get_sync(Gio.BusType.SYSTEM).call_sync('org.freedesktop.login1', '/org/freedesktop/login1', 'org.freedesktop.login1.Manager', 'CanSuspend', None, None, Gio.DBusCallFlags.NO_AUTO_START, 500, None)
        return r.unpack()[0] not in ('na', 'no')
    except GLib.Error: return True  # sans réponse, lxqt-leave dira lui-même ce qu'il en est


class Menu(Ecran):
    feuille_menu = None

    def __init__(self, nom):
        super().__init__('Recherche' if nom == 'recherche' else 'Menu Démarrer', type_hint=Gdk.WindowTypeHint.DIALOG)
        classe(self, 'menu')
        self.nom, self.cherche_seul = nom, nom == 'recherche'
        self.coin, self.rayon = FORMES[self.style]
        if Menu.feuille_menu is None:
            Menu.feuille_menu = Gtk.CssProvider()
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), Menu.feuille_menu, Gtk.STYLE_PROVIDER_PRIORITY_USER + 2)
        tuiles = ''.join(f'.menu button.tuile-{i} {{ background-color: {self.couleur(LOGICIELS[i][2])}; }}\n' for g in TUILES.values() for i in g)
        Menu.feuille_menu.load_from_data((CSS.format(coin=self.coin, rayon=self.rayon, **self.teintes) + tuiles).encode())
        self.set_keep_above(True)
        self.set_skip_pager_hint(True)
        ecran = Gdk.Display.get_default()
        self.zone = (ecran.get_primary_monitor() or ecran.get_monitor(0)).get_workarea()  # sans la barre

        self.applis, self.reste = self.applications(), None
        self.premier, self.arrets = None, None
        self.champ = Gtk.Entry()
        self.champ.get_accessible().set_name('Rechercher sur ce PC')
        self.champ.connect('changed', self.change)
        self.champ.connect('activate', lambda _: self.premier and self.ouvre(self.premier))
        # L'invite de GTK disparaît dès que le champ a le clavier, donc toujours ici : la nôtre reste jusqu'à la première lettre.
        self.invite = texte('Rechercher sur ce PC', 'invite', halign=Gtk.Align.START, margin_start=10 if self.style in ('gnome', 'mac') else 16)
        self.saisie = Gtk.Overlay()
        self.saisie.add(self.champ)
        self.saisie.add_overlay(self.invite)
        self.saisie.set_overlay_pass_through(self.invite, True)
        self.resultats = boite(True, 0)
        # Le menu du clic droit prendrait le clavier, et tout se refermerait.
        self.champ.connect('button-press-event', lambda _, e: e.button == 3)
        self.champ.connect('popup-menu', lambda _: True)
        # Le premier résultat, qu'Entrée ouvre, n'est coloré que pendant la saisie : ensuite, c'est le cadre du clavier qui compte.
        self.champ.connect('notify::has-focus', lambda *_: (classe if self.champ.has_focus() else sans)(self.resultats, 'saisit'))
        self.pages = Gtk.Stack(vhomogeneous=False)
        self.add({'windows': self.facon_10, 'windows11': self.facon_11}.get(self.style, self.barre)())

        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
        self.connect('button-press-event', self.clic)
        self.connect('key-press-event', self.touche)
        self.connect('notify::is-active', lambda *_: self.is_active() or self.perdu())
        self.connect('map-event', lambda *_: self.retient(10))
        self.connect('size-allocate', lambda *_: self.place())
        self.get_child().show_all()
        self.change()
        if self.style == 'windows' and not self.cherche_seul: self.set_focus(None)
        else: self.champ.grab_focus()
        self.place()
        self.show()
        # L'heure du serveur : sans elle, une fenêtre ouverte par la barre peut rester sans clavier.
        self.present_with_time(GdkX11.x11_get_server_time(self.get_window()))

    # Ouvrir, placer, refermer

    def place(self):
        z, (l, h) = self.zone, self.get_size()
        if self.style == 'windows': self.move(z.x, z.y + z.height - h)
        elif self.style == 'windows11': self.move(z.x + (z.width - l) // 2, z.y + z.height - h - 12)
        else: self.move(z.x + (z.width - l) // 2, z.y + int(z.height * 0.19))

    def retient(self, essais):
        """Prend les clics de tout l'écran, pour se refermer au premier clic ailleurs, même sur la barre ou le bureau."""
        if not self.get_mapped(): return False
        r = Gdk.Display.get_default().get_default_seat().grab(self.get_window(), Gdk.SeatCapabilities.ALL_POINTING, True, None, None, None)
        # Le bouton de la souris qui a ouvert le menu est parfois encore enfoncé.
        if r != Gdk.GrabStatus.SUCCESS and essais: GLib.timeout_add(80, lambda: self.retient(essais - 1) and False)
        return False

    def clic(self, _, e):
        (x, y), (l, h) = self.get_position(), self.get_size()
        if not (x <= e.x_root < x + l and y <= e.y_root < y + h): self.destroy()
        return False

    def perdu(self):
        global dernier
        if self.get_mapped():
            dernier = (self.nom, time.monotonic())
            self.destroy()

    def ouvre(self, chose):
        self.destroy()
        chose.ouvre()

    def touche(self, _, e):
        if e.keyval == Gdk.KEY_Escape:
            if self.arrets and self.arrets.get_visible(): self.arrets.popdown()
            else: self.destroy()
            return True
        if self.arrets and self.arrets.get_visible(): return False
        if e.keyval in (Gdk.KEY_Down, Gdk.KEY_Up) and (self.champ.has_focus() or self.get_focus() is None):
            b = self.debut()
            if b: b.grab_focus()
            return True
        commande = e.state & (Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.MOD1_MASK | Gdk.ModifierType.SUPER_MASK)
        lettre = Gdk.keyval_to_unicode(e.keyval) > 32 and e.keyval not in (Gdk.KEY_Delete, Gdk.KEY_KP_Delete)
        if not commande and (lettre or (Gdk.keyval_name(e.keyval) or '').startswith('dead_') or e.keyval == Gdk.KEY_BackSpace) and not self.champ.has_focus():
            if e.keyval != Gdk.KEY_BackSpace: self.pages.set_visible_child_name('recherche')
            self.champ.grab_focus_without_selecting()  # la touche suit son chemin jusqu'au champ
        return False

    def debut(self):
        """Où vont les flèches en quittant le champ : la première chose de la page affichée."""
        page = self.pages.get_visible_child_name()
        ici = self.resultats if page == 'recherche' else self.debuts.get(page)
        return next((b for b in ici.get_children() if isinstance(b, Gtk.Button)), None) if ici else None

    # Ce qu'il y a à montrer

    def couleur(self, c): return {ENCRE: '#46566A', GRIS: '#5F6E7E'}.get(c, c) if self.nuit else c  # l'encre se perdrait sur un fond sombre

    def dessine(self, trait, couleur):
        return lambda taille: dessin(trait, taille, fond=self.couleur(couleur), rayon=0 if self.style == 'windows' else 0.26)

    def applications(self):
        a = [Chose(LOGICIELS[i][0], 'Réglage' if i == 'reglages' else 'Application', LOGICIELS[i][4], self.dessine(*LOGICIELS[i][1:3]), lambda i=i: ouvre(i)) for i in presents()]
        self.nos = dict(zip(presents(), a))
        a.append(Chose('Mises à jour', 'Réglage', 'mettre mise à jour nouveautés version update pixel os', self.dessine('boucle', self.teintes['plein']), lambda: importlib.import_module('maj').bascule('maj')))
        for nom, info in tous():
            if info.get_id() in DOUBLES: continue
            epars = os.path.exists(f'{NOUS}/grille/applications/{info.get_id()}')  # déjà dans « Réglages » : on le trouve en cherchant
            reglage = epars or 'Settings' in (info.get_categories() or '')
            a.append(Chose(nom, 'Réglage' if reglage else 'Application', ' '.join([info.get_generic_name() or '', *info.get_keywords()]), du_theme(info.get_icon()), lambda i=info: ouvre_info(i), not epars))
        return sorted(a, key=lambda c: c.cle)

    def trouve(self):
        q = plat(self.champ.get_text())
        if not q: return [self.nos[i] for i in ('fichiers', 'internet', 'plume', 'eid', 'photos', 'courriel', 'reglages') if i in self.nos][:5]
        if self.reste is None:  # lus à la première lettre seulement
            chez = GLib.filename_to_uri(GLib.get_home_dir())
            self.reste = [Chose('Dossier personnel', 'Dossier', 'mes fichiers', self.dessine('user', self.teintes['plein']), lambda: ouvre_uri(chez))]
            self.reste += [Chose(n, 'Dossier', m, self.dessine(t, self.teintes['plein']), lambda d=d: ouvre_uri(GLib.filename_to_uri(dossier(d)))) for n, t, d, m in DOSSIERS if dossier(d)]
            self.reste += recents(60)
        notes = [(c.rang(q), c) for c in self.applis + self.reste]
        return [c for r, c in sorted((n for n in notes if n[0] is not None), key=lambda n: (n[0], n[1].genre == 'Réglage'))][:7]

    def change(self, *_):
        texte_, q = self.champ.get_text(), plat(self.champ.get_text())
        self.invite.set_visible(not texte_)
        if not q and not self.cherche_seul:
            self.premier = None
            self.pages.set_visible_child_name('accueil')
            return
        for w in self.resultats.get_children(): w.destroy()
        vus = self.trouve()
        self.premier = vus[0] if vus else None
        for c in vus:
            b = self.ligne(c, 32, 46)
            b.get_child().pack_end(texte(c.genre, 'note'), False, False, 0)
            if c is self.premier and q: classe(b, 'premier')
            self.resultats.add(b)
        if not vus: self.resultats.add(texte(f'Rien trouvé pour « {texte_.strip()} ».', 'note', margin=16, max_width_chars=40))
        self.resultats.show_all()
        self.pages.set_visible_child_name('recherche')

    # Les pièces

    def bouton(self, dedans, action, *classes, nom='', **k):
        b = classe(Gtk.Button(**k), *classes)
        b.add(dedans)
        b.connect('clicked', lambda _: action())
        if nom:
            b.get_accessible().set_name(nom)
            b.set_tooltip_text(nom)
        return b

    def ligne(self, c, taille, haut):
        t = texte(c.nom, ellipsize=3)
        t.set_line_wrap(False)
        return self.bouton(boite(False, 12, c.vue(taille), t), lambda: self.ouvre(c), 'ligne', height_request=haut)

    def case(self, c):
        t = texte(c.nom, centre=True, ellipsize=3, max_width_chars=12)
        t.set_line_wrap(False)
        return self.bouton(boite(True, 7, c.vue(40), t), lambda: self.ouvre(c), 'ligne', 'case', nom=c.nom)

    def trait(self, nom, taille=20): return dessin(nom, taille, self.teintes['encre'], epais=1.6)

    def deroule(self, contenu, **k):
        s = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, overlay_scrolling=False, **k)
        s.add(contenu)
        contenu.set_focus_vadjustment(s.get_vadjustment())  # la liste suit les flèches du clavier
        return s

    def liste(self, taille):
        """Toutes les applications, sous leur première lettre."""
        b, lettre = boite(True, 0), ''
        for c in self.applis:
            if not c.liste: continue
            l = c.cle[:1].upper()
            if l.isdigit(): l = '#'
            if l != lettre:
                b.add(texte(l, 'lettre', margin_start=14, height_request=30))
                lettre = l
            b.add(self.ligne(c, taille, 40))
        return b

    def bouton_arret(self):
        b = self.bouton(self.trait('marche'), lambda: self.montre_arrets(b), 'ligne', 'rail', nom='Marche/Arrêt')
        return b

    def montre_arrets(self, b):
        if self.arrets is None:
            self.arrets = Gtk.Popover(relative_to=b, position=Gtk.PositionType.TOP, modal=True)
            veille = veille_possible()
            self.arrets.add(boite(True, 0, *(self.bouton(boite(False, 14, self.trait(t), texte(n)), lambda o=o: (self.destroy(), lance(o)), 'ligne', width_request=220)
                                             for n, t, o in ARRETS if veille or o != '--suspend')))
            self.arrets.get_child().show_all()
        self.arrets.popup()

    # Les trois formes

    def facon_10(self):
        chez = GLib.filename_to_uri(GLib.get_home_dir())
        rail = boite(True, 0, valign=Gtk.Align.END)
        def va(nom, t, f): rail.add(self.bouton(self.trait(t), lambda: (self.destroy(), f()), 'ligne', 'rail', nom=nom))
        va('Dossier personnel', 'user', lambda: ouvre_uri(chez))
        for n, t, d, _ in DOSSIERS[:2]:
            if dossier(d): va(n, t, lambda d=d: ouvre_uri(GLib.filename_to_uri(dossier(d))))
        if 'reglages' in self.nos: va('Réglages', 'roue', self.nos['reglages'].ouvre)
        rail.add(self.bouton_arret())

        toutes = self.liste(30)
        cote = boite(True, 0, margin=12, margin_start=14, margin_end=16)
        for titre, ids in TUILES.items():
            grille, x, y = Gtk.Grid(row_spacing=4, column_spacing=4, column_homogeneous=True, margin_bottom=14), 0, 0
            for i in (i for i in ids if i in self.nos):
                l = 2 if i in LARGES and x < 2 else 1
                grille.attach(self.tuile(i), x, y, l, 1)
                x += l
                if x == 3: x, y = 0, y + 1
            for n in range(x if not y else 3, 3): grille.attach(Gtk.Box(), n, 0, 1, 1)  # une rangée incomplète garde des tuiles carrées
            if grille.get_children(): cote.add(texte(titre, 'nom', margin_top=4, margin_bottom=8)); cote.add(grille)
        accueil = Gtk.Box()
        accueil.pack_start(self.deroule(toutes, width_request=262), False, False, 0)
        accueil.pack_start(cote, True, True, 0)
        self.debuts = {'accueil': toutes}
        self.pages.add_named(accueil, 'accueil')

        # Le champ en bas, juste au-dessus de la barre : là où la main le cherche.
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin=12)
        page.pack_start(self.deroule(self.resultats), True, True, 0)
        page.pack_end(self.saisie, False, False, 0)
        self.pages.add_named(page, 'recherche')
        tout = Gtk.Box()
        tout.set_size_request(668, min(606, self.zone.height - 20))
        tout.pack_start(rail, False, False, 0)
        tout.pack_start(self.pages, True, True, 0)
        return tout

    def tuile(self, i):
        c = self.nos[i]
        pile = Gtk.Overlay()
        pile.add(Gtk.Box(width_request=104, height_request=104))
        pile.add_overlay(classe(signe(i, 46, self.couleur(LOGICIELS[i][2])), 'dessin'))
        pile.add_overlay(texte(c.nom, halign=Gtk.Align.START, valign=Gtk.Align.END, margin_start=8, margin_bottom=6))
        return self.bouton(pile, lambda: self.ouvre(c), 'tuile', f'tuile-{i}', nom=c.nom)

    def facon_11(self):
        def grille(cases, colonnes, espace=4):
            g = Gtk.Grid(row_spacing=espace, column_spacing=espace, column_homogeneous=True)
            for n, c in enumerate(cases): g.attach(c, n % colonnes, n // colonnes, 1, 1)
            return g

        def tete(titre, bouton=None):
            t = boite(False, 0, texte(titre, 'nom'), height_request=36)
            if bouton: t.pack_end(bouton, False, False, 0)
            return t

        def vers(page):
            self.pages.set_visible_child_name(page)
            self.debut().grab_focus()

        epingles = grille([self.case(c) for i in LOGICIELS for c in [self.nos.get(i)] if c], 6)
        accueil = boite(True, 6, tete('Épinglé', self.bouton(texte('Toutes les applications'), lambda: vers('toutes'), 'petit')), epingles)
        docs = recents(6)
        if docs:
            cases = []
            for c in docs:
                noms = [texte(c.nom, ellipsize=2, max_width_chars=26), texte(c.ou, 'note', ellipsize=3)]
                for t in noms: t.set_line_wrap(False)
                cases.append(self.bouton(boite(False, 12, c.vue(32), boite(True, 0, *noms, valign=Gtk.Align.CENTER)), lambda c=c: self.ouvre(c), 'ligne', height_request=50, tooltip_text=c.nom))
            accueil.pack_start(tete('Nos recommandations'), False, False, 0)
            accueil.pack_start(grille(cases, 2), False, False, 0)
        toutes = self.liste(28)
        page = boite(True, 6, tete('Toutes les applications', self.bouton(texte('Retour'), lambda: vers('accueil'), 'petit')))
        page.pack_start(self.deroule(toutes), True, True, 0)
        # Sur un petit écran, l'accueil défile au lieu de déborder.
        self.debuts = {'accueil': epingles, 'toutes': toutes}
        for w, n in ((self.deroule(accueil), 'accueil'), (page, 'toutes'), (self.deroule(self.resultats), 'recherche')): self.pages.add_named(w, n)

        self.saisie.set_property('margin', 24)
        self.saisie.set_margin_bottom(10)
        self.pages.set_margin_start(24); self.pages.set_margin_end(24); self.pages.set_margin_bottom(12)
        chez, nom = GLib.filename_to_uri(GLib.get_home_dir()), GLib.get_real_name()
        nom = GLib.get_user_name() if nom in ('', 'Unknown') else nom
        compte = self.bouton(boite(False, 12, dessin('user', 32, fond=self.teintes['plein'], rayon=0.5), texte(nom, 'nom')), lambda: (self.destroy(), ouvre_uri(chez)), 'ligne', tooltip_text='Ouvrir mon dossier personnel')
        rang = Gtk.Box(margin=6, margin_start=18, margin_end=18)
        rang.pack_start(compte, False, False, 0)
        rang.pack_end(self.bouton_arret(), False, False, 0)
        pied = classe(Gtk.Box(), 'pied')
        pied.pack_start(rang, True, True, 0)
        tout = boite(True, 0, self.saisie)
        tout.pack_start(self.pages, True, True, 0)
        tout.pack_start(pied, False, False, 0)
        tout.set_size_request(640, min(700 if docs else 520, self.zone.height - 24))
        return tout

    def barre(self):
        classe(self.saisie, 'grande')
        self.debuts = {}
        self.pages.add_named(Gtk.Box(), 'accueil')
        self.pages.add_named(classe(self.resultats, 'traits'), 'recherche')
        rang = boite(False, 8, dessin('loupe', 26, self.teintes['doux'], epais=1.8), margin_start=20, margin_end=12)
        rang.pack_start(self.saisie, True, True, 0)
        return boite(True, 0, rang, self.pages, width_request=660)


ouvert, dernier = None, ('', 0)


def bascule(nom):
    global ouvert
    if nom == 'demarrer' and not apparence().startswith('windows'): return importlib.import_module('accueil').bascule('applis')
    if ouvert:
        avant = ouvert.nom
        ouvert.destroy()
        if avant == nom: return
    # Le clic ou la touche qui devait refermer a déjà fait perdre le clavier au menu : ne pas le rouvrir.
    elif dernier[0] == nom and time.monotonic() - dernier[1] < 0.6: return
    ouvert = Menu(nom)
    ouvert.connect('destroy', oublie)


def oublie(_):
    global ouvert
    ouvert = None
