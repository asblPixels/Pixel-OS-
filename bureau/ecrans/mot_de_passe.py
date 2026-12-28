"""La demande de mot de passe de Pixel OS, pour polkit (Agent) et pour sudo (demande_sudo).

Le mot de passe n'est jamais vérifié, gardé ni écrit ici : il va droit au programme du système qui l'attend."""
import os, re, sys
import gi
gi.require_version('Polkit', '1.0')
gi.require_version('PolkitAgent', '1.0')
from gi.repository import Gdk, Gio, GLib, Gtk, Polkit, PolkitAgent
from commun import NOUS, Ecran, boite, classe, image, texte

ESSAIS = 3
GENERIQUE = 'Ce programme veut modifier votre ordinateur.'
FAUX = 'Ce n’est pas le bon mot de passe. Réessayez.'


class Demande(Ecran):
    """valide(mot de passe) et annule() sont appelés au plus une fois par question."""
    def __init__(self, message, programme, valide, annule, compte='', icone=''):
        super().__init__('Mot de passe', window_position=Gtk.WindowPosition.CENTER, type_hint=Gdk.WindowTypeHint.DIALOG)
        self.set_keep_above(True)
        self.valide, self.annule = valide, annule
        s, mac = self.style, self.style == 'mac'
        self.champ = Gtk.Entry(visibility=False, input_purpose=Gtk.InputPurpose.PASSWORD, activates_default=True,
                               secondary_icon_name='view-reveal-symbolic', secondary_icon_tooltip_text='Montrer ce que je tape')
        self.champ.get_accessible().set_name('Mot de passe')
        self.champ.connect('icon-press', self.montre)
        self.etat = texte('', 'alerte', centre=mac, no_show_all=True)
        self.oui = classe(Gtk.Button(label='Oui' if s.startswith('windows') else 'Autoriser', can_default=True), 'principal')
        self.non = Gtk.Button(label='Non' if s.startswith('windows') else 'Annuler')
        self.oui.connect('clicked', lambda _: self.envoie())
        self.non.connect('clicked', lambda _: self.annule())

        qui = f'Mot de passe de {compte}' if compte else 'Votre mot de passe'
        mots = [texte(message, 'nom', centre=mac, max_width_chars=30 if mac else 44)]
        if programme: mots.append(texte(f'Programme : {programme}', 'note', centre=mac, max_width_chars=34 if mac else 50, wrap_mode=2, lines=3, ellipsize=3, tooltip_text=programme))
        saisie = boite(True, 6, texte(qui, 'note', centre=mac), self.champ, self.etat)
        logo = Gtk.Image(icon_name=icone or 'dialog-password', pixel_size=64 if mac else 48, valign=Gtk.Align.START)
        rang = Gtk.Box(spacing=10, homogeneous=True)
        for b in ((self.oui, self.non) if s.startswith('windows') else (self.non, self.oui)): rang.add(b)

        if mac:  # étroite, tout au centre
            tout = boite(True, 16, logo, *mots, saisie, rang, margin=24, width_request=290)
        elif s == 'gnome':  # Pix demande
            corps = boite(True, 14, texte('J’ai besoin de votre accord', 'titre'), *mots, saisie, rang, margin=28, width_request=390)
            cote = classe(Gtk.Box(), 'creux')
            cote.add(boite(True, 0, image(f'{NOUS}/bienvenue/ecoute.png', 210), margin=22, valign=Gtk.Align.CENTER))
            tout = boite(False, 0, cote, corps)
        else:  # façon Windows : le bandeau, la question, les deux boutons côte à côte
            corps = boite(False, 18, logo, boite(True, 8, *mots), margin=22)
            if s == 'windows':
                tete = classe(boite(True, 6, margin=0), 'bandeau')
                tete.add(boite(True, 4, texte('Contrôle du compte', 'note'), texte('Autorisez-vous cette action ?', 'titre', max_width_chars=40), margin=16, margin_start=22))
            else:
                tete = boite(True, 4, texte('Contrôle du compte', 'note'), texte('Autorisez-vous cette action ?', 'titre', max_width_chars=40), margin=22, margin_bottom=0)
            saisie.set_property('margin', 22); saisie.set_margin_top(0)
            pied = classe(Gtk.Box(), 'creux')
            rang.set_property('margin', 22); rang.set_hexpand(True)
            pied.add(rang)
            tout = boite(True, 0, tete, corps, saisie, pied, width_request=460)
        self.add(tout)
        self.set_default(self.oui)
        self.connect('delete-event', lambda *_: self.annule() or True)
        self.connect('key-press-event', lambda _, e: e.keyval == Gdk.KEY_Escape and (self.annule() or True))
        self.show_all()
        self.champ.grab_focus()
        self.present_with_time(Gdk.CURRENT_TIME)

    def montre(self, champ, *_):
        champ.set_visibility(not champ.get_visibility())
        champ.set_icon_from_icon_name(Gtk.EntryIconPosition.SECONDARY, 'view-conceal-symbolic' if champ.get_visibility() else 'view-reveal-symbolic')

    def envoie(self):
        if not self.oui.get_sensitive(): return
        self.attend(True)
        secret = self.champ.get_text()
        self.champ.set_text('')
        self.valide(secret)

    def attend(self, oui):
        for w in (self.oui, self.champ): w.set_sensitive(not oui)
        if not oui: self.champ.grab_focus()

    def dis(self, t):
        self.etat.set_text(t)
        self.etat.set_visible(bool(t))


INTERFACE = '''<node><interface name="org.freedesktop.PolicyKit1.AuthenticationAgent">
<method name="BeginAuthentication"><arg type="s" direction="in"/><arg type="s" direction="in"/><arg type="s" direction="in"/><arg type="a{ss}" direction="in"/><arg type="s" direction="in"/><arg type="a(sa{sv})" direction="in"/></method>
<method name="CancelAuthentication"><arg type="s" direction="in"/></method></interface></node>'''
CHEMIN = '/be/asblpixels/PixelOS/Agent'


class Agent:
    """Répond à polkit. Une demande à la fois ; les suivantes attendent leur tour."""
    def __init__(self, sujet=None):
        self.file, self.ici = [], None
        self.bus = Gio.bus_get_sync(Gio.BusType.SYSTEM)
        self.bus.register_object(CHEMIN, Gio.DBusNodeInfo.new_for_xml(INTERFACE).interfaces[0], self.appel, None, None)
        if sujet is None:
            session = Polkit.UnixSession.new_for_process_sync(os.getpid(), None)
            sujet = ('unix-session', {'session-id': GLib.Variant('s', session.get_session_id())})
        self.sujet = sujet
        self.inscrit()
        # polkit oublie ses agents quand il redémarre, par exemple après une mise à jour.
        self.premier = True
        Gio.bus_watch_name_on_connection(self.bus, 'org.freedesktop.PolicyKit1', Gio.BusNameWatcherFlags.NONE, lambda *_: self.revient(), None)

    def inscrit(self):
        self.bus.call_sync('org.freedesktop.PolicyKit1', '/org/freedesktop/PolicyKit1/Authority', 'org.freedesktop.PolicyKit1.Authority', 'RegisterAuthenticationAgent',
                           GLib.Variant('((sa{sv})ss)', (self.sujet, os.environ.get('LANG', 'fr_BE.UTF-8'), CHEMIN)), None, Gio.DBusCallFlags.NONE, -1, None)

    def revient(self):
        if self.premier: self.premier = False; return
        try: self.inscrit()
        except GLib.Error as e: print(f'polkit ne répond plus : {e.message}', file=sys.stderr, flush=True); os._exit(1)  # l'agent de LXQt prend le relais

    def appel(self, _bus, envoyeur, _chemin, _interface, methode, arguments, reponse):
        # Seul polkit, qui tourne avec les droits du système, peut ouvrir ou fermer cette fenêtre.
        maitre = self.bus.call_sync('org.freedesktop.DBus', '/org/freedesktop/DBus', 'org.freedesktop.DBus', 'GetNameOwner',
                                    GLib.Variant('(s)', ('org.freedesktop.PolicyKit1',)), None, Gio.DBusCallFlags.NONE, -1, None).unpack()[0]
        if envoyeur != maitre: return reponse.return_dbus_error('org.freedesktop.DBus.Error.AccessDenied', 'Refusé')
        a = arguments.unpack()
        if methode == 'BeginAuthentication':
            self.file.append(Question(self, reponse, *a))
            self.suivante()
        else:
            for q in [self.ici, *self.file]:
                if q and q.cookie == a[0]: q.finit('org.freedesktop.PolicyKit1.Error.Cancelled')
            reponse.return_value(None)

    def suivante(self):
        if self.ici is None and self.file:
            self.ici = self.file.pop(0)
            self.ici.commence()


class Question:
    def __init__(self, agent, reponse, action, message, icone, _details, cookie, identites):
        self.agent, self.reponse, self.message, self.icone, self.cookie = agent, reponse, message, icone, cookie
        self.programme = ''
        # La phrase toute faite de pkexec, en anglais ou presque : on n'en garde que le programme, entre guillemets.
        nomme = action == 'org.freedesktop.policykit.exec' and re.search(r"[`'‘“«]\s*(.+?)\s*['’”»](?=\s|$)", message)
        if nomme: self.message, self.programme = GENERIQUE, nomme[1]
        uids = [i[1]['uid'] for i in identites if i[0] == 'unix-user']
        self.uid = os.getuid() if os.getuid() in uids else uids[0] if uids else None
        self.session = self.fenetre = None
        self.essai, self.fini = 0, False

    def commence(self):
        if self.uid is None: return self.finit('org.freedesktop.PolicyKit1.Error.Failed')
        compte = '' if self.uid == os.getuid() else Polkit.UnixUser.new(self.uid).to_string().split(':', 1)[1]
        self.fenetre = Demande(self.message, self.programme, self.repond, lambda: self.finit('org.freedesktop.PolicyKit1.Error.Cancelled'), compte, self.icone)
        self.fenetre.attend(True)
        self.essaie()

    def essaie(self):
        self.essai += 1
        self.session = s = PolkitAgent.Session.new(Polkit.UnixUser.new(self.uid), self.cookie)
        s.connect('request', self.question)
        s.connect('show-error', lambda _, t: self.fenetre and self.fenetre.dis(t))
        s.connect('show-info', lambda _, t: self.fenetre and self.fenetre.dis(t))
        s.connect('completed', self.resultat)
        s.initiate()

    def question(self, _, _texte, visible):
        if self.fini: return
        self.fenetre.champ.set_visibility(visible)
        self.fenetre.attend(False)

    def repond(self, secret): self.session.response(secret)

    def resultat(self, session, gagne):
        if self.fini or session is not self.session: return
        if gagne: self.finit()
        elif self.essai < ESSAIS:
            self.fenetre.dis(FAUX)
            self.essaie()
        else: self.finit('org.freedesktop.PolicyKit1.Error.Failed')

    def finit(self, erreur=None):
        if self.fini: return
        self.fini = True
        if self.session and erreur: self.session.cancel()
        if self.fenetre: self.fenetre.destroy()
        if erreur: self.reponse.return_dbus_error(erreur, 'Pas d’accord donné')
        else: self.reponse.return_value(None)
        if self.agent.ici is self: self.agent.ici = None
        elif self in self.agent.file: self.agent.file.remove(self)
        self.agent.suivante()


def demande_sudo():
    """sudo lance ce programme (SUDO_ASKPASS) et lit le mot de passe sur sa sortie. Il le relance si la réponse est fausse."""
    pere = os.getppid()
    try:
        with open(f'/proc/{pere}/cmdline', 'rb') as f: mots = f.read().decode(errors='replace').split('\0')[1:-1]
    except OSError: mots = []
    if '--' in mots: mots = mots[mots.index('--') + 1:]  # sudo a déjà découpé ses options sur place
    while mots and mots[0].startswith('-'): mots.pop(0)
    marque = os.path.join(GLib.get_user_runtime_dir(), f'pixel-os-sudo-{pere}')
    deja = os.path.exists(marque)
    code = [1]
    def valide(secret):
        open(marque, 'w').close()
        sys.stdout.write(secret + '\n'); sys.stdout.flush()
        code[0] = 0
        f.destroy()
    f = Demande(GENERIQUE, ' '.join(mots), valide, lambda: f.destroy())
    if deja: f.dis(FAUX); os.remove(marque)
    f.connect('destroy', Gtk.main_quit)
    Gtk.main()
    return code[0]
