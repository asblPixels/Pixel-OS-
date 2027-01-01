"""Son, écran et notifications, réglés dans nos propres pages : ce que l'ordinateur propose, et comment le changer."""
import os, re
from commun import CONFIG, Ecran, Gdk, GLib, Gtk, boite, classe, lit, texte
from centre import commande

ECRAN = f'{CONFIG}/ecran'  # l'ordre donné à xrandr, rejoué à l'ouverture de session (pixel-os session)
AVIS = os.path.join(GLib.get_user_config_dir(), 'lxqt/notifications.conf')


def sons(sorte):
    """[(numéro, nom, choisi ?)] des sorties (Sinks) ou des micros (Sources)."""
    r, dedans = [], False
    for l in (commande('wpctl', 'status') or '').split('\n'):
        if re.search(r'[├└]─ \w', l): dedans = f' {sorte}:' in l
        elif l and not l.startswith(' '): dedans = False  # « Video », après « Audio »
        m = re.match(r'[ │]+(\*?) +(\d+)\. (.+?)(?: +\[vol.*)?$', l) if dedans else None
        if m: r.append((m[2], m[3].strip(), bool(m[1])))
        if l.startswith('Video'): break
    return r


def choisit_son(numero): commande('wpctl', 'set-default', numero)


def ecrans():
    """[dict(nom, modes, mode, choisi)] des écrans branchés ; mode vide : il est éteint."""
    r, ici = [], None
    for l in (commande('xrandr', '--current') or '').split('\n'):
        m = re.match(r'(\S+) (connected|disconnected)( primary)?', l)
        if m:
            ici = dict(nom=m[1], modes=[], mode='', ideal='', premier=bool(m[3]), place=next(iter(re.findall(r' \d+x\d+(\+\d+\+\d+)', l)), '')) if m[2] == 'connected' else None
            if ici: r.append(ici)
            continue
        m = re.match(r'\s+(\d+x\d+)\s+(.*)', l)
        if ici and m:
            if m[1] not in ici['modes']: ici['modes'].append(m[1])
            if '*' in m[2]: ici['mode'] = m[1]
            if '+' in m[2]: ici['ideal'] = m[1]
    return r


def appelle(e):
    """Le nom d'un écran, sans le jargon de sa prise quand c'est celui du portable."""
    return 'le portable' if e['nom'].startswith(('eDP', 'LVDS', 'DSI')) else f'l’écran {e["nom"].split("-")[0]}'


def disposition(e):
    """Comment deux écrans se partagent l'image."""
    a, b = e[:2]
    if not a['mode'] or not b['mode']: return 'un' if a['mode'] else 'deux'
    return 'copie' if a['place'] == b['place'] else 'cote'


def ordre(e, comment):
    a, b = e[:2]
    if comment == 'un': return ['--output', a['nom'], '--auto', '--primary', '--output', b['nom'], '--off']
    if comment == 'deux': return ['--output', b['nom'], '--auto', '--primary', '--output', a['nom'], '--off']
    if comment == 'cote': return ['--output', a['nom'], '--auto', '--primary', '--pos', '0x0', '--output', b['nom'], '--auto', '--right-of', a['nom']]
    commun = next((m for m in a['modes'] if m in b['modes']), '')
    if not commun: return []
    return ['--output', a['nom'], '--mode', commun, '--primary', '--pos', '0x0', '--output', b['nom'], '--mode', commun, '--same-as', a['nom']]


def maintenant(e):
    """L'ordre qui remet les écrans comme ils sont."""
    r = []
    for x in e: r += ['--output', x['nom']] + (['--mode', x['mode'], '--pos', (x['place'] or '+0+0')[1:].replace('+', 'x')] + (['--primary'] if x['premier'] else []) if x['mode'] else ['--off'])
    return r


def applique(mots): return bool(mots) and commande('xrandr', *mots, limite=10) is not None


class Garder(Ecran):
    """Après un changement d'écran : sans réponse en 15 secondes, tout revient. Une image illisible ne bloque donc personne."""
    def __init__(self, neuf, avant, suite):
        super().__init__('Votre écran', window_position=Gtk.WindowPosition.CENTER_ALWAYS, type_hint=Gdk.WindowTypeHint.DIALOG)
        self.neuf, self.avant, self.suite, self.reste = neuf, avant, suite, 15
        self.mots = texte('')
        oui, non = classe(Gtk.Button(label='Garder'), 'principal'), Gtk.Button(label='Revenir')
        oui.connect('clicked', lambda _: self.fini(True))
        non.connect('clicked', lambda _: self.fini(False))
        self.add(boite(True, 16, texte('Vous voyez bien ?', 'titre'), self.mots, boite(False, 10, oui, non, halign=Gtk.Align.END), margin=26))
        self.connect('key-press-event', lambda _, e: e.keyval == Gdk.KEY_Escape and (self.fini(False) or True))
        self.dit()
        self.minuterie = GLib.timeout_add_seconds(1, self.baisse)
        self.show_all(); self.present_with_time(Gdk.CURRENT_TIME); non.grab_focus()

    def dit(self): self.mots.set_text(f'Sinon, l’écran redevient comme avant dans {self.reste} s.')

    def baisse(self):
        self.reste -= 1
        if self.reste > 0: self.dit(); return True
        self.minuterie = 0
        self.fini(False)
        return False

    def fini(self, garde):
        if self.minuterie: GLib.source_remove(self.minuterie)
        if garde:
            os.makedirs(CONFIG, exist_ok=True)
            with open(ECRAN, 'w', encoding='utf-8') as f: f.write(' '.join(self.neuf) + '\n')
        else: applique(self.avant)
        self.destroy()
        self.suite()


def avis(cle, defaut):
    return next((l.split('=', 1)[1].strip() for l in lit(AVIS).split('\n') if l.startswith(f'{cle}=')), defaut)


def regle_avis(cle, valeur):
    """Une seule ligne change ; lxqt-notificationd relit son fichier tout seul."""
    lignes = [l for l in lit(AVIS, '[General]').split('\n') if not l.startswith(f'{cle}=')]
    if '[General]' not in lignes: lignes.insert(0, '[General]')
    lignes.insert(lignes.index('[General]') + 1, f'{cle}={valeur}')
    os.makedirs(os.path.dirname(AVIS), exist_ok=True)
    with open(f'{AVIS}.neuf', 'w', encoding='utf-8') as f: f.write('\n'.join(lignes) + '\n')
    os.replace(f'{AVIS}.neuf', AVIS)
