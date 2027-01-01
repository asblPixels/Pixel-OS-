"""« Capturer l'écran » : une image, une zone, un film, ou le texte d'une image. Tout se fait sur l'ordinateur, rien n'est envoyé.

Lancé comme un programme (capture.py FICHIER X Y L H LARGEUR oui|non), il filme à part : l'écran ne se fige pas, et le film survit à nos menus."""
import glob, os, re, shutil, subprocess, sys

ELEMENTS = ('ximagesrc', 'videoscale', 'x264enc', 'avenc_aac', 'pulsesrc', 'mp4mux')


def filme(fichier, x, y, l, h, large, micro):
    """Filme jusqu'à la fermeture de l'entrée : par notre bouton, ou parce que le service s'est arrêté. Code 3 : plus de place."""
    import gi, signal
    gi.require_version('Gst', '1.0')
    from gi.repository import GLib, Gst
    Gst.init(None)
    if not all(Gst.ElementFactory.find(e) for e in ELEMENTS): return 2
    if not fichier: return 0  # on demandait seulement si c'est possible
    x, y, l, h, large = map(int, (x, y, l, h, large))
    large = min(l, large)
    haut = h * large // l
    # 15 images par seconde, et une file qui saute des images plutôt que de retenir un petit PC. « baseline » et I420 : lisibles par un téléphone.
    # Le film s'écrit par morceaux de 2 s : une coupure de courant n'en perd que la fin.
    tube = Gst.parse_launch(
        f'ximagesrc use-damage=false startx={x} starty={y} endx={x + l - 1} endy={y + h - 1} ! video/x-raw,framerate=15/1 ! queue max-size-buffers=4 leaky=downstream '
        f'! videoscale ! videoconvert ! video/x-raw,format=I420,width={large // 2 * 2},height={haut // 2 * 2},pixel-aspect-ratio=1/1 '
        '! x264enc speed-preset=ultrafast pass=quant quantizer=23 key-int-max=75 threads=2 ! video/x-h264,profile=constrained-baseline ! queue ! film.video_0 '
        + ('pulsesrc ! queue ! audioconvert ! audioresample ! avenc_aac ! queue ! film.audio_0 ' if micro == 'oui' else '')
        + 'mp4mux name=film fragment-duration=2000 fragment-mode=first-moov-then-finalise ! filesink name=sortie')
    tube.get_by_name('sortie').set_property('location', fichier)
    boucle, code = GLib.MainLoop(), [0]

    def fin(c=0):
        code[0] = code[0] or c
        tube.send_event(Gst.Event.new_eos())
        GLib.timeout_add_seconds(20, boucle.quit)  # si une pièce ne répond plus
        return False

    def message(_, m):
        if m.type == Gst.MessageType.EOS: boucle.quit()
        elif m.type == Gst.MessageType.ERROR: print(m.parse_error(), file=sys.stderr); code[0] = 1; boucle.quit()

    def place():
        if shutil.disk_usage(os.path.dirname(fichier)).free > 5e8: return True
        return fin(3)

    bus = tube.get_bus()
    bus.add_signal_watch()
    bus.connect('message', message)
    GLib.io_add_watch(0, GLib.PRIORITY_DEFAULT, GLib.IOCondition.HUP | GLib.IOCondition.IN, lambda *_: fin())
    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGTERM, fin)
    GLib.timeout_add_seconds(5, place)
    if tube.set_state(Gst.State.PLAYING) == Gst.StateChangeReturn.FAILURE: code[0] = 1
    else: boucle.run()
    tube.set_state(Gst.State.NULL)
    return code[0]


if __name__ == '__main__':
    sys.exit(filme(*(sys.argv[1:] if len(sys.argv) == 8 else ('', 0, 0, 0, 0, 0, ''))))

from commun import FORMES, NOUS, Ecran, Gdk, GdkPixbuf, Gio, GLib, Gtk, boite, classe, lit, texte
from logiciels import dessin
from maj import au_calme, sortie

LANGUES = ('fra', 'nld', 'eng')
ATTENTE = 350  # le temps que notre fenêtre ait vraiment quitté l'écran, effets compris
CSS = '''
.capture button.tuile {{ background-color: {creux}; padding: 14px 6px; }}
.capture button.tuile label {{ font-size: 15px; font-weight: 600; }}
.capture button.ferme {{ background-color: transparent; padding: 3px; min-width: 28px; min-height: 28px; }}
.capture button.ferme:hover {{ background-color: {survol}; border-color: transparent; }}
.capture scrolledwindow {{ border: 2px solid {doux}; border-radius: {rayon}px; }}
.capture textview, .capture textview text {{ background: none; font-size: 16px; caret-color: {encre}; }}
.capture textview text selection {{ background-color: {plein}; color: #FFFFFF; }}
.capture check {{ background-image: none; background-color: {fond}; border: 2px solid {doux}; min-width: 18px; min-height: 18px; }}
.capture check:checked {{ background-color: {plein}; border-color: {plein}; color: #FFFFFF; }}
.ecran.arret button {{ background-color: transparent; border: none; padding: 4px 12px; }}
.ecran.zone label {{ background-color: {fond}; border-radius: {rayon}px; padding: 10px 18px; }}
'''


def dossier(sorte, defaut):
    """Images/Captures ou Vidéos/Captures, créé au besoin."""
    d = os.path.join(GLib.get_user_special_dir(sorte) or os.path.expanduser(f'~/{defaut}'), 'Captures')
    os.makedirs(d, exist_ok=True)
    return d


def images(): return dossier(GLib.UserDirectory.DIRECTORY_PICTURES, 'Images')
def videos(): return dossier(GLib.UserDirectory.DIRECTORY_VIDEOS, 'Vidéos')


def nom(d, quoi, fin):
    base = f'{d}/{quoi} du {GLib.DateTime.new_now_local().format("%Y-%m-%d à %Hh%Mm%S")}'
    n = next(n for n in ('', *(f' ({i})' for i in range(2, 999))) if not os.path.exists(f'{base}{n}.{fin}'))
    return f'{base}{n}.{fin}'


def ouvre(chemin):
    try: Gio.AppInfo.launch_default_for_uri(GLib.filename_to_uri(chemin), None)
    except GLib.Error as e: print(f'Capture : {e.message}', flush=True)


def photo():
    """Tous les écrans, sans le pointeur."""
    r = Gdk.get_default_root_window()
    return Gdk.pixbuf_get_from_window(r, 0, 0, r.get_width(), r.get_height())


# --- Le texte d'une image

def langues(): return [l for l in LANGUES if glob.glob(f'/usr/share/tesseract-ocr/*/tessdata/{l}.traineddata')] if shutil.which('tesseract') else []


def lecture(image, lances):
    """Le texte d'une image, par Tesseract, sur cet ordinateur. Il lit mieux de grandes lettres : une capture est agrandie."""
    l, h = image.get_width(), image.get_height()
    e = min(3, 3200 / max(l, h))
    l, h = max(1, round(l * e)), max(1, round(h * e))
    image = image.composite_color_simple(l, h, GdkPixbuf.InterpType.BILINEAR, 255, 64, 0xFFFFFF, 0xFFFFFF)
    png = image.save_to_bufferv('png', ['compression'], ['1'])[1]
    for page in ('3', '6'):  # 3 : une page et ses colonnes ; 6 : un petit bloc, que 3 rate parfois
        try:
            p = subprocess.Popen(['nice', 'tesseract', '-', '-', '-l', '+'.join(langues()), '--psm', page, '--dpi', '300'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env={**os.environ, 'OMP_THREAD_LIMIT': '1'})
            lances.append(p)
            t = p.communicate(png)[0].decode(errors='replace')
        except OSError: return ''
        t = re.sub(r'\n{3,}', '\n\n', t.replace('\f', '')).strip()
        if t or p.returncode: return t
    return ''


# --- Ce qui manque s'ajoute par la liste des logiciels (logiciels/liste.txt)

def poids(cle):
    """Ce qu'il y a à télécharger sur ce PC, d'après ses propres listes : « 12 Mo », ou ''."""
    paquets = next((l.split('|')[5].split() for l in lit(f'{NOUS}/logiciels.txt').split('\n') if l.startswith(f'{cle}|')), [])
    octets = sum(map(int, re.findall(r"^'.*' \S+ (\d+) ", sortie('apt-get', '-qq', '--print-uris', 'install', *paquets)[1], re.M))) if paquets else 0
    return f'{max(1, round(octets / 1e6))} Mo' if octets else ''


class Zone(Gtk.Window):
    """L'image de l'écran, figée et assombrie : on y trace un cadre. Rend ce morceau, ou None."""
    def __init__(self, image, teintes, suite):
        super().__init__(type=Gtk.WindowType.POPUP)  # au-dessus de tout, barre comprise
        classe(self, 'ecran', 'zone')
        r = Gdk.get_default_root_window()
        self.image, self.suite, self.l, self.h = image, suite, r.get_width(), r.get_height()
        self.fond = Gdk.cairo_surface_create_from_pixbuf(image, 0, r)
        self.trait = Gdk.RGBA(); self.trait.parse(teintes['fort'])
        self.depart = self.cadre = None
        self.set_size_request(self.l, self.h)
        self.toile = Gtk.DrawingArea()
        self.toile.connect('draw', self.peint)
        self.mot = texte('Tracez un cadre avec la souris. Échap pour annuler.', 'nom', wrap_mode=0, halign=Gtk.Align.START, valign=Gtk.Align.START)
        self.mot.set_line_wrap(False)
        pile = Gtk.Overlay(child=self.toile)
        pile.add_overlay(self.mot); pile.set_overlay_pass_through(self.mot, True)
        self.add(pile)
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK | Gdk.EventMask.POINTER_MOTION_MASK)
        self.connect('button-press-event', self.appuie)
        self.connect('motion-notify-event', self.glisse)
        self.connect('button-release-event', self.lache)
        self.connect('key-press-event', lambda _, e: e.keyval == Gdk.KEY_Escape and (self.fini() or True))
        self.move(0, 0)
        pile.show_all()
        z = moniteur().get_geometry()
        self.mot.set_margin_start(z.x + max(0, z.width - self.mot.get_preferred_width()[1]) // 2); self.mot.set_margin_top(z.y + 60)
        self.show()
        self.essais = 0
        if self.tient(): GLib.timeout_add(50, self.tient)

    def tient(self):
        """Prend la souris et le clavier. Le raccourci qui nous a ouverts les garde parfois un instant."""
        if self.suite is None: return False
        self.essais += 1
        croix = Gdk.Cursor.new_from_name(self.get_display(), 'crosshair')
        pris = self.get_display().get_default_seat().grab(self.get_window(), Gdk.SeatCapabilities.ALL, True, croix, None, None) == Gdk.GrabStatus.SUCCESS
        if not pris and self.essais > 30: self.fini()  # sans clavier, Échap ne marcherait pas
        return not pris and self.essais <= 30

    def peint(self, _, c):
        c.set_source_surface(self.fond, 0, 0); c.paint()
        c.set_source_rgba(0, 0, 0, 0.5); c.paint()
        if not self.cadre: return
        c.rectangle(*self.cadre); c.set_source_surface(self.fond, 0, 0); c.fill()
        x, y, l, h = self.cadre
        Gdk.cairo_set_source_rgba(c, self.trait); c.set_line_width(2)
        c.rectangle(x - 1, y - 1, l + 2, h + 2); c.stroke()

    def appuie(self, _, e):
        if e.type != Gdk.EventType.BUTTON_PRESS: return
        if e.button != 1: return self.fini()
        self.depart = e.x, e.y
        self.mot.hide()

    def glisse(self, _, e):
        if not self.depart: return
        a, b = self.depart, (min(max(e.x, 0), self.l), min(max(e.y, 0), self.h))
        x, y = (int(min(a[i], b[i])) for i in (0, 1))
        self.cadre = x, y, int(max(a[0], b[0])) - x, int(max(a[1], b[1])) - y
        self.toile.queue_draw()

    def lache(self, _, e):
        if e.button != 1 or not self.depart: return
        self.glisse(None, e)
        if min(self.cadre[2:]) < 5: self.depart = self.cadre = None; self.mot.show(); self.toile.queue_draw(); return  # un simple clic : on recommence
        e = self.image.get_width() / self.l  # écrans très fins
        self.fini(self.image.new_subpixbuf(*(round(v * e) for v in self.cadre)).copy())

    def fini(self, morceau=None):
        suite, self.suite = self.suite, None
        if not suite: return
        self.get_display().get_default_seat().ungrab()
        self.destroy()
        suite(morceau)


def moniteur():
    """L'écran où se trouve la souris."""
    d = Gdk.Display.get_default()
    return d.get_monitor_at_point(*d.get_default_seat().get_pointer().get_position()[1:])


class Arret(Ecran):
    """Le point rouge qui arrête le film, dans un coin. Il ne prend jamais le clavier."""
    def __init__(self, arrete):
        super().__init__('Arrêter le film', type_hint=Gdk.WindowTypeHint.UTILITY, accept_focus=False, skip_pager_hint=True, opacity=0.85)
        classe(self, 'arret')
        if FORMES[self.style][0] > 10: self.set_role('pixel-os-10')  # trop petit pour un grand arrondi
        self.set_keep_above(True); self.stick()
        self.temps, self.debut = texte('0:00', 'nom', width_chars=5), GLib.get_monotonic_time()
        rond = dessin('rond', 20, '#E0314A', epais=18)
        b = Gtk.Button(child=boite(False, 8, rond, self.temps), tooltip_text='Arrêter le film')
        b.get_accessible().set_name('Arrêter le film')
        b.connect('clicked', lambda _: b.set_sensitive(False) or arrete())
        self.add(b)
        b.show_all()
        z, (_, t) = moniteur().get_workarea(), self.get_preferred_size()
        self.move(z.x + z.width - t.width - 14, z.y + z.height - t.height - 14)
        self.show()
        tic = GLib.timeout_add_seconds(1, self.avance)
        self.connect('destroy', lambda _: GLib.source_remove(tic))

    def avance(self):
        s = (GLib.get_monotonic_time() - self.debut) // 1000000
        self.temps.set_text(f'{s // 60}:{s % 60:02}')
        return True


class Capture(Ecran):
    ici = film = None  # la fenêtre, et le programme qui filme
    feuille_ici = None

    def __init__(self):
        super().__init__('Capturer l’écran', window_position=Gtk.WindowPosition.CENTER_ALWAYS, type_hint=Gdk.WindowTypeHint.DIALOG)
        classe(self, 'capture')
        if Capture.feuille_ici is None:
            Capture.feuille_ici = Gtk.CssProvider()
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), Capture.feuille_ici, Gtk.STYLE_PROVIDER_PRIORITY_USER + 2)
        Capture.feuille_ici.load_from_data(CSS.format(rayon=FORMES[self.style][1], **self.teintes).encode())
        self.lances = []  # lectures de texte en cours : fermer la fenêtre les arrête
        self.add(boite(True, 0, margin=24))
        self.connect('key-press-event', lambda _, e: e.keyval == Gdk.KEY_Escape and (self.destroy() or True))
        self.connect('destroy', self.ferme)

    def ferme(self, _):
        for p in self.lances:
            if p.poll() is None: p.kill()
        if Capture.ici is self: Capture.ici = None

    def montre(self, titre, *pieces, boutons=()):
        """Une page : son titre, ses pièces, ses boutons (nom, geste), le principal d'abord."""
        corps = self.get_child()
        for w in corps.get_children(): w.destroy()
        fermer = classe(Gtk.Button(child=Gtk.Image(icon_name='window-close-symbolic', pixel_size=16), tooltip_text='Fermer', valign=Gtk.Align.START), 'ferme')
        fermer.get_accessible().set_name('Fermer')
        fermer.connect('clicked', lambda _: self.destroy())
        haut = Gtk.Box()
        haut.pack_start(texte(titre, 'titre'), True, True, 0); haut.pack_end(fermer, False, False, 0)
        rang = boite(False, 10, halign=Gtk.Align.END)
        for n, (mot, geste) in enumerate(boutons):
            b = classe(Gtk.Button(label=mot), *(() if n else ('principal',)))
            b.connect('clicked', lambda b, g=geste: g(b))
            rang.add(b)
        page = boite(True, 18, haut, *pieces, *((rang,) if boutons else ()))
        corps.add(page)
        self.show_all()
        self.present_with_time(Gdk.CURRENT_TIME)
        if boutons: rang.get_children()[0].grab_focus()

    def attend(self, titre, mot):
        roue = Gtk.Spinner(width_request=32, height_request=32, active=True)
        roue.get_accessible().set_name('Travail en cours')
        self.montre(titre, boite(False, 14, roue, texte(mot, max_width_chars=44)))

    def suite(self, geste):
        """Le même geste, oublié si la fenêtre a été fermée entre-temps."""
        return lambda *r: geste(*r) if Capture.ici is self else None

    def accueil(self, _=None):
        tuiles, premiere = Gtk.Box(spacing=10, homogeneous=True), None
        for mot, trait, geste in (('Tout l’écran', 'ecran', self.tout), ('Une zone', 'zone', self.zone), ('Filmer l’écran', 'video', self.prepare_film), ('Copier le texte', 'texte', self.texte_ecran)):
            b = classe(Gtk.Button(width_request=132), 'tuile')
            b.add(boite(True, 10, dessin(trait, 40, self.teintes['fort'], epais=1.5), texte(mot, centre=True, max_width_chars=10)))
            b.get_accessible().set_name(mot)
            b.connect('clicked', lambda _, g=geste: g())
            tuiles.add(b)
            premiere = premiere or b
        choix = Gtk.Button(label='Choisir une photo…', valign=Gtk.Align.CENTER)
        choix.connect('clicked', self.choisit)
        bas = Gtk.Box(spacing=14)
        bas.pack_start(texte('Le texte peut aussi venir d’une photo que vous avez déjà.', 'note', max_width_chars=36), True, True, 0)
        bas.pack_end(choix, False, False, 0)
        self.montre('Capturer l’écran', tuiles, bas)
        premiere.grab_focus()

    # --- Images

    def cache(self, geste):
        """Notre fenêtre s'efface d'abord : elle ne figure jamais sur l'image."""
        self.hide()
        GLib.timeout_add(ATTENTE, lambda: self.suite(geste)() and False)

    def tout(self): self.cache(lambda: self.apercu(photo()))

    def zone(self): self.cache(lambda: Zone(photo(), self.teintes, self.suite(lambda i: self.apercu(i) if i else self.accueil())))

    def texte_ecran(self): self.outil('texte', langues, lambda: self.cache(lambda: Zone(photo(), self.teintes, self.suite(lambda i: self.lis(i) if i else self.accueil()))))

    def apercu(self, image):
        place = moniteur().get_workarea()
        e = min(1, 620 / image.get_width(), min(380, place.height - 280) / image.get_height())
        vue = Gtk.Image.new_from_pixbuf(image.scale_simple(max(1, round(image.get_width() * e)), max(1, round(image.get_height() * e)), GdkPixbuf.InterpType.BILINEAR))
        vue.get_accessible().set_name('Aperçu de la capture')
        note = texte('', 'note')

        def copie(_):
            Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_image(image)
            note.set_text('Copiée. Collez-la où vous voulez avec Ctrl + V.')

        def enregistre(b):
            b.set_sensitive(False)
            def ecrit():
                try: image.savev(nom(images(), 'Capture', 'png'), 'png', [], []); return True
                except (OSError, GLib.Error) as e: print(f'Capture : {e}', flush=True); return False
            def dit(bon):
                note.set_text('Enregistrée dans Images, dossier Captures.' if bon else 'Impossible de l’enregistrer. Le disque est peut-être plein.')
                b.set_sensitive(not bon)
            au_calme(ecrit, self.suite(dit))
        self.montre('Votre capture', vue, note, boutons=[('Copier', copie), ('Enregistrer', enregistre), ('Ouvrir le dossier', lambda _: ouvre(images())), ('Nouvelle capture', self.accueil)])

    # --- Texte

    def choisit(self, _):
        d = Gtk.FileChooserDialog(title='Choisir une photo', transient_for=self, modal=True, action=Gtk.FileChooserAction.OPEN)
        d.add_buttons('Annuler', Gtk.ResponseType.CANCEL, 'Ouvrir', Gtk.ResponseType.ACCEPT)
        d.set_default_response(Gtk.ResponseType.ACCEPT)
        f = Gtk.FileFilter(); f.set_name('Images'); f.add_pixbuf_formats(); d.add_filter(f)
        d.set_current_folder(GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_PICTURES) or GLib.get_home_dir())
        def repond(_, r):
            chemin = d.get_filename() if r == Gtk.ResponseType.ACCEPT else None
            d.destroy()
            if chemin: self.texte_photo(chemin)
        d.connect('response', repond)
        d.show()
        z = moniteur().get_workarea()
        # Après son ouverture, où il choisit une taille qui fait sortir ses boutons d'un petit écran
        d.connect('map-event', lambda *_: GLib.idle_add(lambda: d.resize(min(860, z.width - 40), min(540, z.height - 80)) or d.move(z.x + (z.width - 860) // 2, z.y + 30)) and False)

    def texte_photo(self, chemin):
        def charge():
            try: return GdkPixbuf.Pixbuf.new_from_file(chemin).apply_embedded_orientation()
            except GLib.Error as e: print(f'Capture : {e.message}', flush=True)
        def charge_et_lit():
            self.attend('Je lis le texte…', 'Quelques secondes. L’image reste sur votre ordinateur.')
            au_calme(charge, self.suite(lambda i: self.lis(i) if i else self.montre('Je ne peux pas ouvrir cette image', texte('Elle est peut-être abîmée, ou d’un format que je ne connais pas.'), boutons=[('Retour', self.accueil)])))
        self.outil('texte', langues, charge_et_lit)

    def lis(self, image):
        self.attend('Je lis le texte…', 'Quelques secondes. L’image reste sur votre ordinateur.')
        au_calme(lambda: lecture(image, self.lances), self.suite(self.lu))

    def lu(self, t):
        if not t: return self.montre('Je n’ai pas trouvé de texte', texte('Essayez avec un cadre plus serré, ou une photo plus nette et bien droite.', max_width_chars=44), boutons=[('Recommencer', self.accueil)])
        vue = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, left_margin=12, right_margin=12, top_margin=10, bottom_margin=10)
        vue.get_accessible().set_name('Texte trouvé')
        mots = vue.get_buffer()
        mots.set_text(t)
        cadre = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, width_request=560, height_request=260, child=vue)
        note = texte('Relisez et corrigez si besoin, puis cliquez sur « Copier ».', 'note')
        def copie(_):
            Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(mots.get_text(*mots.get_bounds(), False), -1)
            note.set_text('Copié. Collez-le où vous voulez avec Ctrl + V.')
        self.montre('Voici le texte', cadre, note, boutons=[('Copier', copie), ('Nouvelle capture', self.accueil)])

    # --- Ce qui manque

    def outil(self, cle, present, geste):
        if present(): return geste()
        mot = {'texte': 'Pour lire le texte d’une image, il manque un petit outil : Tesseract. Il connaît le français, le néerlandais et l’anglais, et travaille sans Internet.',
               'film': 'Pour filmer, il manque un petit outil : GStreamer.'}[cle]
        def installe(_):
            self.attend('J’ajoute l’outil…', 'Cela peut prendre quelques minutes.')
            au_calme(lambda: sortie('pkexec', '/usr/local/bin/pixel-os-logiciels', '--installe', cle, delai=None), self.suite(fini))
        def fini(_):
            if present(): geste()
            else: self.montre('L’outil n’est pas installé', texte('Vérifiez Internet, puis réessayez.'), boutons=[('Réessayer', installe), ('Retour', self.accueil)])
        def propose(taille):
            self.montre('Un outil à ajouter', texte(mot, max_width_chars=48), texte(f'{taille} à télécharger, une seule fois.' if taille else 'À télécharger une seule fois.', 'note'), boutons=[('Ajouter', installe), ('Retour', self.accueil)])
        self.attend('Un instant…', 'Je regarde ce qu’il faut.')
        au_calme(lambda: poids(cle), self.suite(propose))

    # --- Film

    def prepare_film(self):
        self.attend('Un instant…', 'Je prépare la caméra.')
        def regarde():
            from appareils import sons
            return subprocess.run([sys.executable, '-I', __file__], stdin=subprocess.DEVNULL).returncode == 0, bool(sons('Sources'))
        def demande(r):
            pret, a_micro = r
            if not pret: return self.outil('film', lambda: False, self.prepare_film)
            micro = Gtk.CheckButton(label='Enregistrer aussi ma voix, avec le micro')
            self.montre('Filmer l’écran', texte('Tout ce que montre l’écran sera filmé. Un petit bouton rouge, en bas à droite, arrête le film. La touche Impr. écran aussi.', max_width_chars=48),
                        *((micro,) if a_micro else ()), boutons=[('Commencer', lambda _: self.cache(lambda: self.filme(micro.get_active()))), ('Retour', self.accueil)])
        au_calme(regarde, self.suite(demande))

    def filme(self, micro):
        """Le film continue même si cette fenêtre se ferme."""
        m = moniteur()
        z, e = m.get_geometry(), m.get_scale_factor()
        # Un processeur à deux cœurs garde une image plus petite : il lui reste de quoi travailler.
        large = 1920 if (os.cpu_count() or 1) > 2 else 1366
        try:
            fichier = nom(videos(), 'Film', 'mp4')
            p = subprocess.Popen(['nice', sys.executable, '-I', __file__, fichier, *(str(v * e) for v in (z.x, z.y, z.width, z.height)), str(large), 'oui' if micro else 'non'], stdin=subprocess.PIPE)
        except OSError as x: print(f'Capture : {x}', flush=True); return self.filmee(1, '')
        Capture.film, arret = p, Arret(arrete)
        def fini(code):
            Capture.film = None
            arret.destroy()
            if Capture.ici is None: Capture.ici = Capture()
            Capture.ici.filmee(code, fichier)
        au_calme(p.wait, fini)

    def filmee(self, code, fichier):
        bon = code in (0, 3) and os.path.exists(fichier) and os.path.getsize(fichier) > 0
        if not bon: return self.montre('Le film n’a pas pu se faire', texte('Redémarrez l’ordinateur, puis réessayez.'), boutons=[('Retour', self.accueil)])
        plein = texte('Je l’ai arrêté : le disque est presque plein.', 'alerte')
        self.montre('Votre film est prêt', *((plein,) if code == 3 else ()), texte(f'Il est dans Vidéos, dossier Captures ({max(0.1, os.path.getsize(fichier) / 1e6):.1f} Mo).'.replace('.', ',', 1), max_width_chars=48),
                    boutons=[('Regarder', lambda _: ouvre(fichier)), ('Ouvrir le dossier', lambda _: ouvre(os.path.dirname(fichier))), ('Nouvelle capture', self.accueil)])


def arrete():
    if Capture.film and not Capture.film.stdin.closed: Capture.film.stdin.close()


def occupe(): return bool(Capture.ici or Capture.film)


def bascule(_quoi, chemin=''):
    """« texte » avec un chemin : le texte d'une photo, depuis Fichiers. Pendant un film, la même touche l'arrête."""
    if Capture.film: return arrete()
    if Capture.ici is None: Capture.ici = Capture()
    elif not Capture.ici.get_visible(): return  # une capture est en cours
    if chemin: Capture.ici.texte_photo(chemin)
    else: Capture.ici.accueil()
