"""La fenêtre « Mises à jour » : voir soi-même s'il y a du nouveau, et l'installer d'un clic.

Vérifier ne change rien et ne demande aucun droit. Installer passe par le service de tous les jours (maj/pixel-os-maj) :
fermer cette fenêtre ne coupe donc rien."""
import json, os, re, subprocess, threading
from commun import FORMES, NOUS, Ecran, Gdk, GLib, Gtk, boite, classe, image, lit, texte
from logiciels import dessin, icone

MAJ, ATTENTE = '/usr/local/sbin/pixel-os-maj', '/var/lib/pixel-os/maj'
DEPOTS = 'https://github.com/asblPixels'
NOTES = 'https://api.github.com/repos/asblPixels/Pixel-OS-/releases/tags/v'
LONG = 1800  # caractères de nouveautés affichés, au plus
CSS = '''
.maj .ligne {{ border-top: 1px solid {trait}; padding: 9px 0; }}
.maj .bon {{ color: {fort}; font-weight: 600; }}
.maj .gros {{ font-size: 24px; font-weight: 700; }}
.maj button.grand {{ padding: 12px 26px; }}
.maj button.grand label {{ font-size: 17px; font-weight: 600; }}
.maj button.ferme {{ background-color: transparent; border-radius: {rond}px; padding: 3px; min-width: 28px; min-height: 28px; }}
.maj button.ferme:hover {{ background-color: {survol}; border-color: transparent; }}
.maj .bandeau image {{ color: #FFFFFF; }}
.maj scrolledwindow, .maj viewport {{ background: none; border: none; }}
.maj .nouveau {{ background-color: {creux}; border-radius: {rayon}px; padding: 12px 14px; }}
.maj scrollbar, .maj scrollbar trough {{ background: none; border: none; }}
.maj scrollbar slider {{ background-color: {doux}; border: none; border-radius: 6px; min-width: 7px; min-height: 36px; }}
'''


def sortie(*cmd, delai=30):
    """(code, texte) d'une commande, sans jamais lever d'erreur."""
    try:
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=delai, env={**os.environ, 'LC_ALL': 'C.UTF-8'})
        return r.returncode, r.stdout.decode(errors='replace').strip()
    except (OSError, subprocess.TimeoutExpired): return -1, ''


def au_calme(travail, suite):
    """Fait le travail hors de l'écran, puis donne son résultat à la suite."""
    threading.Thread(target=lambda: GLib.idle_add(lambda r: suite(r) and False, travail()), daemon=True).start()


def derniere(depot):
    """Le numéro de la dernière version publiée, ou '' : la même recherche que pixel-os-maj."""
    code, adresse = sortie('curl', '-fsSL', '--max-time', '20', '-o', '/dev/null', '-w', '%{url_effective}', f'{DEPOTS}/{depot}/releases/latest')
    v = adresse.rsplit('/v', 1)[-1]
    return v if code == 0 and re.fullmatch(r'[0-9][0-9.]{0,20}', v) else ''


def plus_recent(a, b): return sortie('dpkg', '--compare-versions', a, 'gt', b or '0')[0] == 0


def page(version):
    """La page de la version, telle qu'elle est écrite. '' si elle ne répond pas."""
    try: t = json.loads(sortie('curl', '-fsSL', '--max-time', '10', '--max-filesize', '300000', NOTES + version, delai=15)[1])['body'] or ''
    except (ValueError, KeyError, TypeError): return ''
    return re.sub(r'<[^>]*>|\r', '', str(t)[:20000])


def essentiel(version):
    """(genre, [titres]) pour l'avis : la ligne « Type : … » et les débuts en gras de docs/versions.md."""
    t = page(version)
    genre = re.search(r'^Type : (correction|nouveautés et corrections|nouveautés)$', t, re.M)
    titres = [re.sub(r'[\s.:]+$', '', x)[:70] for x in re.findall(r'^[-*] +\*\*([^*\n]+)\*\*', t, re.M)]
    return genre[1] if genre else '', titres


def nouveautes(version):
    """Ce que dit la page de la version, en texte simple et borné."""
    t = re.sub(r'\*\*|`', '', page(version))
    t = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', t)
    t = re.sub(r'^#+ *', '', t, flags=re.M)
    t = re.sub(r'^[-*] +', '• ', t, flags=re.M)
    t = ''.join(c for c in re.sub(r'\n{3,}', '\n\n', t) if c == '\n' or c.isprintable()).strip()
    return t if len(t) <= LONG else t[:LONG].rsplit(' ', 1)[0] + '…'


def plume_ici():
    code, t = sortie('dpkg-query', '-W', '-f=${db:Status-Status} ${Version}', 'plume')
    return t[10:] if code == 0 and t.startswith('installed ') else ''


def systeme():
    """Combien de paquets attendent, d'après les listes que l'ordinateur rafraîchit chaque jour. -1 : on ne sait pas."""
    code, t = sortie('apt-get', '-s', '-q', 'upgrade')
    return len(re.findall(r'^Inst ', t, re.M)) if code == 0 else -1


def cherche():
    """Tout ce que montre la fenêtre. Rien n'est écrit, rien n'est installé."""
    r = dict(pixel=lit('/opt/pixel-os/version'), plume=plume_ici(), systeme=systeme())
    r['pixel_neuf'] = derniere('Pixel-OS-')
    if not r['pixel_neuf']: return r
    r['a_poser'] = plus_recent(r['pixel_neuf'], r['pixel'])
    r['refusee'] = r['a_poser'] and r['pixel_neuf'] == lit(f'{ATTENTE}/refusee')
    if r['plume']:
        r['plume_neuf'] = derniere('Plume')
        r['plume_a_poser'] = bool(r['plume_neuf']) and plus_recent(r['plume_neuf'], r['plume'])
    if r['a_poser']: r['nouveautes'] = nouveautes(r['pixel_neuf'])
    return r


def prete():
    """La version déjà préparée, qui se posera au prochain allumage."""
    return (lit(f'{ATTENTE}/source/version') or 'nouvelle') if os.path.exists(f'{ATTENTE}/pret') else ''


def en_route():
    """Le service travaille-t-il, lancé par nous ou tout seul ? (« auto-restart » : il attend une heure avant de réessayer)"""
    return sortie('systemctl', 'show', '-p', 'SubState', '--value', 'pixel-os-maj.service', delai=5)[1] == 'start'


def quand(t):
    return t.format('aujourd’hui à %H:%M' if t.format('%F') == GLib.DateTime.new_now_local().format('%F') else 'le %-d %B à %H:%M')


class Fenetre(Ecran):
    feuille_maj = None

    def __init__(self):
        super().__init__('Mises à jour', window_position=Gtk.WindowPosition.CENTER_ALWAYS, type_hint=Gdk.WindowTypeHint.DIALOG)
        self.set_skip_taskbar_hint(False)  # pour la retrouver pendant une installation
        classe(self, 'maj')
        s, mac, rayon = self.style, self.style == 'mac', FORMES[self.style][1]
        if Fenetre.feuille_maj is None:
            Fenetre.feuille_maj = Gtk.CssProvider()
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), Fenetre.feuille_maj, Gtk.STYLE_PROVIDER_PRIORITY_USER + 2)
        Fenetre.feuille_maj.load_from_data(CSS.format(rayon=rayon, rond=rayon if s.startswith('windows') else 20, **self.teintes).encode())

        # La barre du haut, par où l'on déplace la fenêtre
        fermer = classe(Gtk.Button(child=Gtk.Image(icon_name='window-close-symbolic', pixel_size=16), tooltip_text='Fermer', margin=6), 'ferme')
        fermer.get_accessible().set_name('Fermer')
        fermer.connect('clicked', lambda _: self.destroy())
        barre, nom = Gtk.Box(), texte('Mises à jour', 'nom', margin_start=0 if mac else 18)
        if mac: barre.set_center_widget(nom)
        else: barre.pack_start(nom, False, False, 0)
        (barre.pack_start if mac else barre.pack_end)(fermer, False, False, 0)
        if s == 'windows': classe(barre, 'bandeau')
        poignee = Gtk.EventBox(child=barre)
        poignee.connect('button-press-event', lambda _, e: e.button == 1 and self.begin_move_drag(1, int(e.x_root), int(e.y_root), e.time))

        self.pix = {p: image(f'{NOUS}/bienvenue/{p}.png', 140 if mac else 190) for p in ('salut', 'ecoute', 'montre', 'content')}
        pix = Gtk.Box(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER, margin=22 if not mac else 0)
        for i in self.pix.values(): pix.add(i)
        cote = Gtk.Align.CENTER if mac else Gtk.Align.START
        self.titre = texte('', 'gros', centre=mac, max_width_chars=24)
        self.dit = texte('', centre=mac, max_width_chars=46)
        self.roue = Gtk.Spinner(width_request=32, height_request=32, halign=cote)
        self.roue.get_accessible().set_name('Travail en cours')
        self.neuf = texte('', max_width_chars=44, margin=12, wrap_mode=2)
        self.cadre = classe(Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, overlay_scrolling=False, child=self.neuf, max_content_height=150, propagate_natural_height=True), 'nouveau')
        self.cadre.get_accessible().set_name('Nouveautés')
        self.boutons, self.lignes = boite(False, 10, halign=cote), boite(True, 0)
        corps = boite(True, 14, self.titre, self.dit, self.roue, self.cadre, self.boutons, self.lignes, margin=26, width_request=400)
        if mac:
            corps.set_margin_top(14)
            tout = boite(True, 0, poignee, pix, corps)
        else:
            gauche = classe(Gtk.Box(), 'creux')
            gauche.add(pix)
            tout = boite(True, 0, poignee, boite(False, 0, gauche, corps))
        self.add(tout)
        self.connect('key-press-event', lambda _, e: e.keyval == Gdk.KEY_Escape and (self.destroy() or True))
        self.connect('destroy', lambda _: suivi.ferme())
        tout.show_all()

    def montre(self, pose, titre, dit='', boutons=(), lignes=(), neuf='', attente=False):
        """boutons : (nom, action), le principal d'abord. lignes : (logiciel, version, état, à mettre en avant ?)."""
        for p, i in self.pix.items(): i.set_visible(p == pose)
        self.titre.set_text(titre)
        self.dit.set_text(dit)
        self.neuf.set_text(neuf)
        (self.roue.start if attente else self.roue.stop)()
        for b in self.boutons.get_children() + self.lignes.get_children(): b.destroy()
        for nom, action in boutons:
            b = classe(Gtk.Button(label=nom), 'grand', *([] if self.boutons.get_children() else ['principal']))
            b.connect('clicked', lambda _, a: a(), action)
            self.boutons.add(b)
        for nom, version, etat, avant in lignes:
            img = image(f'{NOUS}/symbole{"-clair" if self.nuit else ""}.svg', 26) if nom == 'Pixel OS' else icone('plume', 26) if nom == 'Plume' else dessin('roue', 26, self.teintes['doux'])
            l = classe(boite(False, 12, img, texte(f'{nom} {version}'.strip(), 'nom')), 'ligne')
            l.pack_end(texte(etat, 'bon' if avant else 'note', max_width_chars=36), False, False, 0)
            self.lignes.add(l)
        self.boutons.show_all(); self.lignes.show_all()
        for w, oui in ((self.dit, dit), (self.cadre, neuf), (self.roue, attente), (self.boutons, boutons), (self.lignes, lignes)): w.set_visible(bool(oui))
        if boutons: self.boutons.get_children()[0].grab_focus()


class Suivi:
    """Où l'on en est. Il survit à la fenêtre : on peut la fermer pendant une installation, puis la rouvrir."""
    def __init__(self):
        self.fenetre, self.etat, self.occupe, self.verifie = None, {}, False, None

    def dis(self, *a, **k):
        self.etat = a, k
        if self.fenetre: self.fenetre.montre(*a, **k)

    def ouvre(self):
        self.fenetre = Fenetre()
        if self.occupe: self.fenetre.montre(*self.etat[0], **self.etat[1])
        else:
            self.accueil()
            au_calme(en_route, lambda oui: oui and not self.occupe and self.regarde())
        self.fenetre.present_with_time(Gdk.CURRENT_TIME)

    def ferme(self): self.fenetre = None

    def ferme_tout(self): self.fenetre and self.fenetre.destroy()

    def accueil(self):
        if prete(): return self.pret()
        pixel, plume, passe = lit('/opt/pixel-os/version'), plume_ici(), None
        try: passe = GLib.DateTime.new_from_unix_local(int(os.path.getmtime(f'{ATTENTE}/message')))
        except OSError: pass
        dit = 'Votre ordinateur cherche les nouveautés tout seul, chaque jour. Vous pouvez aussi vérifier vous-même.'
        if self.verifie or passe: dit += f'\n\nDernière recherche : {quand(max(filter(None, (self.verifie, passe)), key=GLib.DateTime.to_unix))}.'
        self.dis('salut', f'Vous avez Pixel\u00a0OS\u00a0{pixel}' if pixel else 'Votre Pixel\u00a0OS', dit, [('Vérifier maintenant', self.verifier)],
                 [('Plume', plume, 'installé', False)] if plume else [])

    def verifier(self):
        self.occupe = True
        self.dis('ecoute', 'Je regarde…', 'Quelques secondes, et je vous dis tout.', attente=True)
        au_calme(cherche, self.trouve)

    def trouve(self, r):
        self.occupe = False
        if not r['pixel_neuf']:
            return self.dis('ecoute', 'Pas d’Internet', 'Je n’arrive pas à joindre le site des mises à jour. Vérifiez le Wi-Fi ou le câble, puis réessayez.\n\nRien n’a changé sur votre ordinateur.', [('Réessayer', self.verifier)])
        self.verifie = GLib.DateTime.new_now_local()
        if prete() == r['pixel_neuf']: return self.pret()
        lignes = [('Pixel OS', r['pixel'], f'{r["pixel_neuf"]} est prête' if r['a_poser'] and not r['refusee'] else 'à jour' if not r['a_poser'] else f'{r["pixel_neuf"]} n’a pas pu s’installer', r['a_poser'])]
        if r['plume']: lignes.append(('Plume', r['plume'], f'{r["plume_neuf"]} est prête' if r['plume_a_poser'] else 'à jour' if r['plume_neuf'] else 'pas de réponse', r['plume_a_poser']))
        corrections = '1 correction arrive toute seule' if r['systeme'] == 1 else f'{r["systeme"]} corrections arrivent toutes seules'
        if r['systeme'] >= 0: lignes.append(('Système', '', corrections if r['systeme'] else 'à jour', False))
        if r['refusee'] and not r.get('plume_a_poser'):
            return self.dis('ecoute', 'Cette version ne convient pas', f'Pixel\u00a0OS\u00a0{r["pixel_neuf"]} n’a pas pu s’installer, et votre ordinateur a gardé la précédente, qui marche. La suivante viendra toute seule.\n\nAide Pixel’s : +32 456 96 03 28', [('Fermer', self.ferme_tout)], lignes)
        if r['a_poser'] and not r['refusee'] or r.get('plume_a_poser'):
            quoi = f'Pixel\u00a0OS\u00a0{r["pixel_neuf"]}' if r['a_poser'] and not r['refusee'] else f'Plume\u00a0{r["plume_neuf"]}'
            return self.dis('montre', f'Une mise à jour est prête : {quoi}', 'Vos fichiers et vos réglages ne changent pas.', [('Mettre à jour maintenant', self.installe), ('Plus tard', self.ferme_tout)], lignes, r.get('nouveautes', ''))
        self.dis('content', 'Votre ordinateur est à jour', f'Vérifié {quand(self.verifie)}.', [('Fermer', self.ferme_tout), ('Vérifier à nouveau', self.verifier)], lignes)

    def installe(self):
        self.occupe = True
        self.dis('content', 'Je m’en occupe…', 'Cela peut prendre quelques minutes. Continuez votre travail : vous pouvez même fermer cette fenêtre, rien ne sera coupé.', attente=True)
        au_calme(lambda: sortie('pkexec', MAJ, '--maintenant', delai=None), lambda r: self.fini(*r))

    def regarde(self):
        """Une mise à jour lancée sans nous, comme celle de tous les jours : on attend sa fin tant que la fenêtre est ouverte."""
        self.dis('content', 'Une mise à jour est en route', 'Elle a commencé toute seule. Vous pouvez fermer cette fenêtre, rien ne sera coupé.', attente=True)
        ici = self.fenetre
        def encore(oui):
            if self.fenetre is not ici: return
            if oui: GLib.timeout_add_seconds(3, lambda: au_calme(en_route, encore))
            else: self.fini(0 if sortie('systemctl', 'show', '-p', 'Result', '--value', 'pixel-os-maj.service', delai=5)[1] == 'success' else 1, lit(f'{ATTENTE}/message'))
        encore(True)

    def fini(self, code, dit):
        self.occupe = False
        dit = dit.split('\n')[-1]
        if prete(): self.pret(dit)
        elif code in (126, 127) or not dit: self.dis('ecoute', 'Rien n’a changé', 'La mise à jour n’a pas démarré.', [('Réessayer', self.installe), ('Fermer', self.ferme_tout)])
        elif code: self.dis('ecoute', 'Ce n’est pas terminé', dit, [('Réessayer', self.installe), ('Fermer', self.ferme_tout)])
        else: self.dis('content', 'C’est fait', dit, [('Fermer', self.ferme_tout)])

    def pret(self, _dit=''):
        self.dis('content', f'Pixel\u00a0OS\u00a0{prete()} est téléchargé', 'Il s’applique en une minute, sans redémarrer ni fermer vos logiciels. Sinon, il se posera au prochain allumage.', [('Appliquer maintenant', self.installe), ('Plus tard', self.ferme_tout)])



suivi = Suivi()


def voir():
    """Depuis l'avis : la fenêtre montre tout de suite la nouveauté."""
    if suivi.fenetre is None: suivi.ouvre()
    if not suivi.occupe and not prete(): suivi.verifier()


def pose():
    """Depuis l'avis : installe tout de suite, et la fenêtre montre où l'on en est."""
    if suivi.fenetre is None: suivi.ouvre()
    if not suivi.occupe: suivi.installe()


def bascule(_nom):
    if suivi.fenetre is None: suivi.ouvre()
    elif suivi.fenetre.is_active(): suivi.ferme_tout()
    else: suivi.fenetre.present_with_time(Gdk.CURRENT_TIME)
