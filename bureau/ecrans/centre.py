"""Le panneau rapide : réseau, lumière, son, couleurs et arrêt. Il ne montre que ce que l'ordinateur possède."""
import concurrent.futures, glob, importlib, os, re, shutil, struct, subprocess, threading
import avis
from commun import COULEURS, NOUS, Ecran, Gdk, Gio, GLib, Gtk, boite, classe, couleur, image, lit, sombre, texte
from logiciels import dessin, ouvre

RFKILL, SINK = '/dev/rfkill', '@DEFAULT_AUDIO_SINK@'
TYPES = {'wlan': 1, 'bluetooth': 2}  # numéros du noyau ; 0 = toutes les radios

CSS = '''
.centre scrolledwindow, .centre viewport {{ background: none; border: 0; }}
.ecran.centre {{ background-color: {creux}; }}
.ecran.centre.gnome {{ background-color: {fond}; }}
.centre .carte {{ background-color: {fond}; border-radius: {rond}px; }}
.ecran.centre button {{ padding: 0; min-height: 0; min-width: 0; }}
.ecran.centre .bascule {{ background-color: {bouton}; border-radius: {rond}px; }}
.ecran.centre.gnome .bascule {{ background-color: {creux}; }}
.ecran.centre.mac .bascule {{ background-color: {fond}; }}
.ecran.centre .bascule.oui {{ background-color: {plein}; }}
.ecran.centre .bascule.oui label {{ color: #FFFFFF; }}
.ecran.centre .bascule:hover {{ border-color: {doux}; }}
.centre .bascule label {{ font-size: 14px; font-weight: 600; }}
.ecran.centre .ligne {{ background: none; }}
.ecran.centre .ligne:hover {{ background-color: {survol}; }}
.centre .ligne label {{ font-size: 14px; }}
.centre .ligne .nom {{ font-size: 15px; }}
.centre .rond {{ background-color: {bouton}; border-radius: 17px; }}
.centre .rond.oui {{ background-color: {plein}; }}
.ecran.centre .pastille {{ border-radius: {pastille}px; border: 3px solid transparent; }}
.ecran.centre .pastille.oui {{ border-color: {encre}; }}
{pastilles}
.centre scale {{ padding: 0; min-height: 30px; }}
.centre scale trough {{ background-image: none; background-color: {trait}; border: 0; border-radius: 3px; min-height: 6px; }}
.centre scale highlight {{ background-image: none; background-color: {fort}; border: 0; border-radius: 3px; min-height: 6px; }}
.centre scale slider {{ background-image: none; background-color: {fort}; border: 0; box-shadow: none; border-radius: 11px; min-width: 22px; min-height: 22px; margin: -8px 0; }}
.centre scale:focus slider {{ box-shadow: 0 0 0 3px {choisi}; }}
'''


# --- Ce que l'ordinateur dit de lui-même. Tout ceci tourne hors du fil d'affichage, avec une limite de temps.

def commande(*mots, limite=2):
    """La réponse d'un programme, ou None s'il manque, échoue ou tarde."""
    try: r = subprocess.run(mots, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=limite, env=dict(os.environ, LC_ALL='C.UTF-8'))
    except (OSError, subprocess.SubprocessError): return None
    return r.stdout.decode(errors='replace') if r.returncode == 0 else None


def lance(*mots, limite=30):
    """Pour nos propres commandes : elles laissent parfois un programme ouvert, qu'il ne faut pas attendre."""
    try: subprocess.run(mots, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=limite)
    except (OSError, subprocess.SubprocessError) as e: print(f'Panneau : {e}', flush=True)


def radios():
    """{sorte: allumée} d'après le noyau. Une radio coupée par un bouton du PC compte comme éteinte."""
    r = {}
    for d in glob.glob('/sys/class/rfkill/*'):
        sorte = lit(f'{d}/type')
        r[sorte] = r.get(sorte, False) or (lit(f'{d}/soft') == '0' and lit(f'{d}/hard', '0') == '0')
    return r


def coupe(sorte, oui):
    """Coupe ou rend les radios d'une sorte, par la porte du noyau ouverte à la personne devant l'écran."""
    try:
        with open(RFKILL, 'wb', buffering=0) as f: f.write(struct.pack('=IBBBB', 0, sorte, 3, oui, 0))
    except OSError as e: print(f'Radios : {e}', flush=True)


def bluez():
    """Les cartes Bluetooth : [(chemin, allumée)], ou None si le service ne répond pas."""
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SYSTEM)
        objets = bus.call_sync('org.bluez', '/', 'org.freedesktop.DBus.ObjectManager', 'GetManagedObjects', None, None, Gio.DBusCallFlags.NONE, 2000, None).unpack()[0]
        return [(c, i['org.bluez.Adapter1'].get('Powered', False)) for c, i in objets.items() if 'org.bluez.Adapter1' in i]
    except GLib.Error: return None


def bluetooth(oui):
    if oui: coupe(TYPES['bluetooth'], False)
    for chemin, _ in bluez() or []:
        try: Gio.bus_get_sync(Gio.BusType.SYSTEM).call_sync('org.bluez', chemin, 'org.freedesktop.DBus.Properties', 'Set', GLib.Variant('(ssv)', ('org.bluez.Adapter1', 'Powered', GLib.Variant('b', oui))), None, Gio.DBusCallFlags.NONE, 5000, None)
        except GLib.Error as e: print(f'Bluetooth : {e.message}', flush=True)
    if not oui: coupe(TYPES['bluetooth'], True)


def avion(oui):
    if oui:
        commande('nmcli', 'radio', 'all', 'off')
        coupe(0, True)
    else:
        coupe(0, False)
        commande('nmcli', 'radio', 'all', 'on')
        bluetooth('bluetooth' in radios())


def ecran_lumineux():
    """Le rétroéclairage que LXQt réglerait : celui du firmware, puis de la carte mère, puis de la carte graphique."""
    trouve = sorted(glob.glob('/sys/class/backlight/*'), key=lambda d: ['firmware', 'platform', 'raw'].index(lit(f'{d}/type')) if lit(f'{d}/type') in ('firmware', 'platform', 'raw') else 3)
    return trouve[0] if trouve else None


def lumiere():
    d = ecran_lumineux()
    if not d or not shutil.which('lxqt-backlight_backend'): return None
    try: return round(100 * int(lit(f'{d}/brightness')) / int(lit(f'{d}/max_brightness')))
    except (ValueError, ZeroDivisionError): return None


def son():
    m = re.search(r'Volume: ([\d.]+)(.*MUTED)?', commande('wpctl', 'get-volume', SINK) or '')
    return None if not m else 0 if m[2] else min(100, round(100 * float(m[1])))


def economie():
    modes = commande('powerprofilesctl', 'list') or ''
    if 'power-saver:' not in modes: return None
    return (commande('powerprofilesctl', 'get') or '').strip() == 'power-saver'


def tourne(programme):
    if not shutil.which(programme): return None
    return commande('pgrep', '-u', str(os.getuid()), '-x', programme) is not None


def veille():
    """Faux seulement si le système dit que ce PC ne sait pas se mettre en veille."""
    try: return Gio.bus_get_sync(Gio.BusType.SYSTEM).call_sync('org.freedesktop.login1', '/org/freedesktop/login1', 'org.freedesktop.login1.Manager', 'CanSuspend', None, None, Gio.DBusCallFlags.NONE, 1000, None).unpack()[0] not in ('na', 'no')
    except GLib.Error: return True


def etat():
    """Tout ce que montre le panneau ; None = ce PC n'a pas cela."""
    r = radios()
    with concurrent.futures.ThreadPoolExecutor(8) as f:
        lus = dict(son=f.submit(son), economie=f.submit(economie), douce=f.submit(tourne, 'redshift'), loupe=f.submit(tourne, 'magnus'), veille=f.submit(veille),
                   wifi=f.submit(commande, 'nmcli', '-t', 'radio', 'wifi'), bluetooth=f.submit(bluez) if 'bluetooth' in r else None)
        e = {n: x and x.result() for n, x in lus.items()}
    # Le réseau peut être coupé par NetworkManager ou par le noyau : il n'est allumé que si les deux sont d'accord.
    e['wifi'] = r['wlan'] and e['wifi'].strip() == 'enabled' if 'wlan' in r and e['wifi'] is not None else None
    e['bluetooth'] = r['bluetooth'] and any(a for _, a in e['bluetooth']) if e['bluetooth'] else None
    e['avion'] = not any(r.values()) if r else None
    e['lumiere'], e['sombre'] = lumiere(), sombre()
    return e


# --- Les pièces du panneau

class Regle(Gtk.Scale):
    """Un curseur de 0 à 100. Pendant qu'on le glisse, seule la dernière valeur part, une commande à la fois."""
    def __init__(self, nom, valeur, applique, bas=0, carres=None):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL, draw_value=False, hexpand=True)
        self.set_range(bas, 100); self.set_increments(5, 10); self.set_value(valeur)
        self.get_accessible().set_name(nom)
        self.applique, self.voulu, self.occupe, self.carres = applique, None, False, carres
        self.connect('value-changed', self.change)

    def change(self, _):
        self.voulu = round(self.get_value())
        if not self.occupe:
            self.occupe = True
            threading.Thread(target=self.envoie, daemon=True).start()

    def envoie(self):
        while self.voulu is not None:
            v, self.voulu = self.voulu, None
            self.applique(v)
        self.occupe = False

    def do_draw(self, c):
        if not self.carres: return Gtk.Scale.do_draw(self, c)
        # Pixel OS : dix petits carrés. La souris et les flèches du clavier marchent comme sur un curseur.
        l, h, ecart = self.get_allocated_width(), self.get_allocated_height(), 5
        cote = (l - 9 * ecart) / 10
        pleins = max(1, round(self.get_value() / 10)) if self.get_value() > 0 else 0
        for n in range(10):
            t = Gdk.RGBA(); t.parse(self.carres[0 if n < pleins else 1])
            Gdk.cairo_set_source_rgba(c, t)
            x, r = n * (cote + ecart), 8
            c.new_sub_path()
            for cx, cy, a in ((x + cote - r, r, -1), (x + cote - r, h - r, 0), (x + r, h - r, 1), (x + r, r, 2)): c.arc(cx, cy, r, a * 1.5708, (a + 1) * 1.5708)
            c.close_path(); c.fill()
        if self.has_visible_focus():
            Gdk.cairo_set_source_rgba(c, t); c.set_line_width(2)
            c.rectangle(1, h - 2, l - 2, 0); c.stroke()
        return True


class Centre(Ecran):
    ici = None

    def __init__(self, e):
        super().__init__('Panneau rapide', type_hint=Gdk.WindowTypeHint.UTILITY, skip_pager_hint=True)
        classe(self, 'centre')
        self.set_keep_above(True)
        self.connect('focus-out-event', lambda *_: self.destroy())
        self.connect('key-press-event', lambda _, k: k.keyval == Gdk.KEY_Escape and (self.destroy() or True))
        self.connect('destroy', self.fini)
        self.feuille_ici = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), self.feuille_ici, Gtk.STYLE_PROVIDER_PRIORITY_USER + 2)
        self.large = {'windows': 380, 'windows11': 370, 'mac': 350, 'gnome': 372}[self.style]
        ecran = Gdk.Display.get_default()
        z = (ecran.get_primary_monitor() or ecran.get_monitor(0)).get_workarea()
        self.zone, self.bord = z, 0 if self.style == 'windows' else 12
        self.rouleau = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, propagate_natural_height=True, max_content_height=z.height - 2 * self.bord, width_request=self.large)
        self.add(self.rouleau)
        self.montre(e)
        self.present_with_time(Gdk.CURRENT_TIME)

    def fini(self, _):
        Gtk.StyleContext.remove_provider_for_screen(Gdk.Screen.get_default(), self.feuille_ici)
        if Centre.ici is self: Centre.ici = None

    def pose(self):
        """Contre le bord droit : sous la barre du haut, ou au-dessus de celle du bas."""
        z, large = self.zone, max(self.large, self.rouleau.get_preferred_width()[1])
        haut = self.rouleau.get_preferred_height_for_width(large)[1]
        if self.style == 'windows': haut = z.height; self.set_size_request(large, haut)
        y = z.y + z.height - haut - self.bord if self.style.startswith('windows') else z.y + self.bord - 2
        self.move(z.x + z.width - large - self.bord, y)

    def montre(self, e):
        self.e = e
        rond = {'gnome': 18, 'windows': 0, 'windows11': 8, 'mac': 14}[self.style]
        pastilles = ''.join(f'.ecran.centre .pastille.{n}, .ecran.centre .pastille.{n}:hover {{ background-color: {c[3]}; }}\n' for n, c in COULEURS.items())
        self.feuille_ici.load_from_data(CSS.format(rond=rond, pastille={'windows': 0, 'mac': 15}.get(self.style, 9), pastilles=pastilles, **self.teintes).encode())
        for w in self.rouleau.get_children(): w.destroy()
        marge = 16 if self.style != 'mac' else 12
        tout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14 if self.style != 'mac' else 10, margin=marge)
        bascules = self.bascules_mac() if self.style == 'mac' else self.bascules()
        pieces = [bascules, *self.regles(), self.couleurs(), self.majs(), self.arrets()]
        if self.style == 'windows':  # en bas, là où la main les cherche
            tout.pack_start(texte('Panneau rapide', 'titre'), False, False, 0)
            tout.pack_start(pieces.pop(4 if len(pieces) == 6 else len(pieces) - 2), False, False, 0)
            tout.pack_start(Gtk.Box(), True, True, 0)
        for w in pieces: tout.pack_start(w, False, False, 0)
        self.rouleau.add(tout)
        self.rouleau.show_all()
        self.pose()
        self.show_all()

    # Chaque bascule : clé de l'état, nom, dessin, ce qu'elle fait
    def liste(self):
        choix = [('wifi', 'Wi-Fi', 'wifi', lambda oui: commande('nmcli', 'radio', 'wifi', 'on' if oui else 'off')),
                 ('bluetooth', 'Bluetooth', 'bluetooth', bluetooth),
                 ('avion', 'Mode avion', 'avion', avion),
                 ('sombre', 'Thème sombre', 'pinceau', lambda oui: lance('pixel-os', 'theme', 'sombre' if oui else 'clair')),
                 ('douce', 'Lumière douce', 'lune', lambda oui: lance('pixel-os', 'vue', 'redshift', 'oui' if oui else 'non')),
                 ('loupe', 'Loupe', 'loupe', lambda oui: lance('pixel-os', 'vue', 'magnus', 'oui' if oui else 'non')),
                 ('economie', 'Économie', 'batterie', lambda oui: commande('powerprofilesctl', 'set', 'power-saver' if oui else 'balanced', limite=10))]
        return [c for c in choix if self.e[c[0]] is not None]

    def bouton(self, cle, nom, va, dedans, *classes):
        oui = self.e[cle]
        b = classe(Gtk.Button(), *classes, *(('oui',) if oui else ()))
        b.add(dedans)
        b.get_accessible().set_name(nom)
        b.get_accessible().set_description('Activé' if oui else 'Désactivé')
        b.connect('clicked', lambda _: self.habille(lambda: va(not oui)) if cle == 'sombre' else self.agit(lambda: va(not oui)))
        return b

    def vers(self, i, nom, dedans):
        b = classe(Gtk.Button(), 'bascule')
        b.add(dedans)
        b.get_accessible().set_name(nom)
        b.connect('clicked', lambda _: self.destroy() or ouvre(i))
        return b

    def trait(self, cle): return '#FFFFFF' if self.e.get(cle) else self.teintes['encre']

    def bascules(self):
        colonnes = 4 if self.style == 'windows' else 3
        g = Gtk.Grid(column_homogeneous=True, column_spacing=10 if colonnes == 3 else 4, row_spacing=10 if colonnes == 3 else 4)
        choix = [*self.liste(), ('capture', 'Capturer', 'capture', None), ('reglages', 'Réglages', 'roue', None)]
        reste = -len(choix) % colonnes
        for n, (cle, nom, trait, va) in enumerate(choix):
            signe = dessin(trait, 26, self.trait(cle), epais=1.8)
            signe.set_halign(Gtk.Align.START)
            dedans = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin=9)
            dedans.pack_start(signe, False, False, 0)
            dedans.pack_end(texte(nom, max_width_chars=8, width_chars=1, lines=2), False, False, 0)
            b = self.bouton(cle, nom, va, dedans, 'bascule') if va else self.vers(cle, nom, dedans)
            b.set_size_request(-1, 84 if self.zone.height >= 700 else 68)
            g.attach(b, n % colonnes, n // colonnes, 1 + (reste if n == len(choix) - 1 else 0), 1)  # la dernière finit la rangée
        return g

    def bascules_mac(self):
        """Les radios en liste à gauche, le reste en petites cartes à droite."""
        radio, autres = classe(boite(True, 2), 'carte'), Gtk.Grid(column_homogeneous=True, row_homogeneous=True, column_spacing=10, row_spacing=10)
        n = 0
        a_radio = self.e['avion'] is not None
        for cle, nom, trait, va in self.liste():
            if cle in ('wifi', 'bluetooth', 'avion'):
                rond = classe(Gtk.Box(width_request=34, height_request=34, valign=Gtk.Align.CENTER), 'rond', *(('oui',) if self.e[cle] else ()))
                rond.pack_start(dessin(trait, 19, self.trait(cle), epais=1.9), True, True, 0)
                b = self.bouton(cle, nom, va, boite(False, 9, rond, boite(True, 0, texte(nom, 'nom'), texte('Activé' if self.e[cle] else 'Désactivé', 'note')), margin=5), 'ligne')
                radio.pack_start(b, True, True, 0)
            else:
                dedans = boite(True, 4, dessin(trait, 22, self.trait(cle)), texte(nom, centre=True, max_width_chars=8, width_chars=1), valign=Gtk.Align.CENTER, margin=2)
                b = self.bouton(cle, nom, va, dedans, 'bascule')
                b.set_size_request(-1, 66)
                colonnes = 2 if a_radio else 4
                autres.attach(b, n % colonnes, n // colonnes, 1, 1)
                n += 1
        b = self.vers('capture', 'Capturer l’écran', boite(True, 4, dessin('capture', 22, self.teintes['encre']), texte('Capturer', centre=True, max_width_chars=8, width_chars=1), valign=Gtk.Align.CENTER, margin=2))
        b.set_size_request(-1, 66)
        colonnes = 2 if a_radio else 4
        autres.attach(b, n % colonnes, n // colonnes, colonnes - n % colonnes, 1)  # elle finit la rangée
        if not a_radio: return autres
        rang = Gtk.Box(spacing=10, homogeneous=True)
        rang.pack_start(radio, True, True, 0); rang.pack_start(autres, True, True, 0)
        return rang

    def regles(self):
        carres = (self.teintes['fort'], self.teintes['trait']) if self.style == 'gnome' else None
        def eclaire(v): lance('pkexec', '/usr/bin/lxqt-backlight_backend', str(v), '%', limite=5)
        def sonne(v):
            commande('wpctl', 'set-volume', '-l', '1.0', SINK, f'{v}%')
            commande('wpctl', 'set-mute', SINK, '0' if v else '1')
        for cle, nom, trait, va, bas in (('lumiere', 'Luminosité', 'soleil', eclaire, 5), ('son', 'Son', 'son', sonne, 0)):  # jamais un écran tout noir
            if self.e[cle] is None: continue
            r = Regle(nom, self.e[cle], va, bas, carres)
            if self.style.startswith('windows'): yield boite_large(dessin(trait, 24, self.teintes['encre']), r)
            elif self.style == 'mac': yield classe(boite(True, 2, texte(nom, 'nom', margin_start=14, margin_top=8), marges(r)), 'carte')
            else: yield boite(True, 6, texte(nom, 'nom'), r)

    def couleurs(self):
        rang = Gtk.Box(spacing=6, homogeneous=True)
        for n in COULEURS:
            b = classe(Gtk.Button(height_request=32, halign=Gtk.Align.CENTER, width_request=32, tooltip_text=n.capitalize()), 'pastille', n, *(('oui',) if n == couleur() else ()))
            b.get_accessible().set_name(f'Couleur : {n}' + (' (choisie)' if n == couleur() else ''))
            b.connect('clicked', lambda _, n=n: self.habille(lambda: lance('pixel-os', 'couleur', n)))
            rang.pack_start(b, True, True, 0)
        b = boite(True, 6, texte('Couleur', 'nom'), rang)
        if self.style != 'mac': return b
        b.set_property('margin', 12)
        return classe(boite(True, 0, b), 'carte')

    def majs(self):
        signe = image(f'{NOUS}/bienvenue/salut.png', 52) if self.style == 'gnome' else dessin('boucle', 26, self.teintes['encre'])
        b = classe(Gtk.Button(), 'ligne')
        rang = boite(False, 12, signe, boite(True, 0, texte('Mises à jour', 'nom'), texte(avis.attend or 'Voir si une nouveauté vous attend', *(() if avis.attend else ('note',))), valign=Gtk.Align.CENTER), margin=8, margin_start=12)
        rang.pack_end(dessin('fleche', 20, self.teintes['doux']), False, False, 6)
        b.add(rang)
        b.get_accessible().set_name('Mises à jour')
        b.connect('clicked', lambda _: self.destroy() or importlib.import_module('maj').bascule('maj'))
        return classe(boite(True, 0, b), 'carte' if self.style != 'gnome' else 'fin')

    def arrets(self):
        rang = Gtk.Box(spacing=6, homogeneous=True)
        for nom, trait, geste in (('Verrouiller', 'cadenas', 'lockscreen'), ('Veille', 'lune', 'suspend'), ('Redémarrer', 'boucle', 'reboot'), ('Éteindre', 'marche', 'shutdown')):
            if geste == 'suspend' and not self.e['veille']: continue
            b = classe(Gtk.Button(height_request=62), 'ligne')
            b.add(boite(True, 5, dessin(trait, 23, self.teintes['encre'], epais=1.8), texte(nom, centre=True, wrap_mode=0), valign=Gtk.Align.CENTER))
            b.get_accessible().set_name(nom)
            def clic(_, geste=geste):
                self.destroy()
                threading.Thread(target=lance, args=('lxqt-leave', f'--{geste}'), daemon=True).start()
            b.connect('clicked', clic)
            rang.pack_start(b, True, True, 0)
        return rang

    def agit(self, geste):
        """Fait le geste hors du fil d'affichage, puis montre ce que l'ordinateur répond, pas ce qu'on espérait."""
        self.rouleau.set_sensitive(False)
        def revient(e):
            if Centre.ici is self: self.rouleau.set_sensitive(True); self.montre(e)
        def fait():
            geste()
            GLib.idle_add(revient, etat())
        threading.Thread(target=fait, daemon=True).start()

    def habille(self, geste):
        """Tout l'écran change de couleurs : le panneau se ferme pour le montrer."""
        self.destroy()
        threading.Thread(target=geste, daemon=True).start()


def marges(w):
    w.set_margin_start(14); w.set_margin_end(14); w.set_margin_bottom(6)
    return w


def boite_large(signe, regle):
    b = boite(False, 14, signe)
    b.pack_start(regle, True, True, 0)
    return b


attente = False


def bascule(_quoi):
    """L'état est lu d'abord, en une fraction de seconde : le panneau s'ouvre complet, sans pièces qui apparaissent."""
    global attente
    if Centre.ici: return Centre.ici.destroy()
    if attente: return
    attente = True
    def montre(e):
        global attente
        attente = False
        Centre.ici = Centre(e)
    threading.Thread(target=lambda: GLib.idle_add(montre, etat()), daemon=True).start()
