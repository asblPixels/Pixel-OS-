"""Prévient avant la panne : disque fatigué, disque plein, batterie usée, une fois par jour ; mémoire pleine, tout de suite. Ne change rien, n'insiste pas."""
import glob, json, os, re, shutil, time
from commun import CONFIG, Gio, GLib, lit
from maj import au_calme

NOTES = ('org.freedesktop.Notifications', '/org/freedesktop/Notifications', 'org.freedesktop.Notifications')
MEMOIRE, JOUR = f'{CONFIG}/sante.json', 24 * 3600
REPARER, SAUVER = ['pixel-os-bienvenue', '--etape', 'Réparer'], ['deja-dup']
ouverts = {}  # avis affiché : ce que fait son bouton


def disques():
    """Ce que les disques disent d'eux-mêmes (SMART), par udisks : [(nom, fatigué ?)]."""
    try:
        objets = Gio.bus_get_sync(Gio.BusType.SYSTEM).call_sync('org.freedesktop.UDisks2', '/org/freedesktop/UDisks2', 'org.freedesktop.DBus.ObjectManager', 'GetManagedObjects', None, None, Gio.DBusCallFlags.NONE, 20000, None).unpack()[0]
    except GLib.Error: return []
    r = []
    for i in objets.values():
        d, ata, nvme = (i.get(f'org.freedesktop.UDisks2.{n}', {}) for n in ('Drive', 'Drive.Ata', 'NVMe.Controller'))
        # NVMe : une batterie interne ou une chauffe passagère ne sont pas des signes d'usure.
        alerte = (ata.get('SmartUpdated') and ata.get('SmartFailing')) or set(nvme.get('SmartCriticalWarning', ())) & {'spare', 'degraded', 'readonly'}
        if ata or nvme: r.append((d.get('Model') or 'Disque', bool(alerte)))
    return r


def batterie():
    """Ce qui reste de la batterie neuve, en pour cent ; None s'il n'y en a pas, ou si elle ne le dit pas."""
    for d in glob.glob('/sys/class/power_supply/BAT*'):
        for mot in ('energy', 'charge'):
            try: plein, neuf = int(lit(f'{d}/{mot}_full')), int(lit(f'{d}/{mot}_full_design'))
            except ValueError: continue
            if neuf > 0 and plein > 0: return min(100, round(100 * plein / neuf))
    return None


def regarde():
    """[(clé, jours avant d'en reparler, titre, phrase, bouton, commande)] de ce qui ne va pas."""
    r = []
    for nom, fatigue in disques():
        if fatigue: r.append((f'disque {nom}', 3, 'Votre disque fatigue', f'« {nom} » annonce une panne. Copiez vos documents sur un disque externe dès aujourd’hui.', 'Sauvegarder', SAUVER))
    d = shutil.disk_usage('/')
    # « Essayer sans installer » : la place vient de la mémoire, pas d'un disque.
    if d.free < 5e9 and not os.path.exists('/run/live/medium'): r.append(('place', 3, 'Votre disque est presque plein', f'Il reste {max(0, d.free / 1e9):.1f} Go. Je peux faire de la place, sans toucher à vos documents.'.replace('.', ',', 1), 'Faire de la place', REPARER))
    b = batterie()
    if b is not None and b < 50: r.append(('batterie', 90, 'Votre batterie est usée', f'Elle ne garde plus que {b} % de sa charge d’origine. L’ordinateur reste sûr ; une batterie neuve lui rendrait son autonomie.', '', None))
    return r


def memoire():
    """Le souci de mémoire, à temps pour enregistrer son travail : après, le noyau ferme lui-même le plus gros programme."""
    m = {k: int(v) for k, v in re.findall(r'^(\w+): +(\d+)', lit('/proc/meminfo'), re.M)}
    # Le disque de secours (zram) est lui-même en mémoire : tant qu'il a de la place, tout va bien.
    if not m or m['MemAvailable'] > .08 * m['MemTotal'] or m['SwapFree'] > .25 * m['SwapTotal']: return []
    return [('memoire', 1 / 48, 'La mémoire est presque pleine', 'Enregistrez votre travail, puis fermez des onglets ou un programme. Sinon, le plus lourd se fermera tout seul, pour que l’ordinateur ne se fige pas.', '', None)]


def dits():
    try: return {str(c): float(t) for c, t in json.loads(lit(MEMOIRE, '{}')).items()}
    except (ValueError, TypeError, AttributeError): return {}


def previent(soucis):
    if not soucis: return
    vus, ici = dits(), time.time()
    for cle, jours, titre, phrase, bouton, commande in soucis:
        if 0 <= ici - vus.get(cle, 0) < jours * JOUR: continue
        gestes = ['ouvre', bouton, 'tard', 'Plus tard'] if commande else []
        try:
            n = Gio.bus_get_sync(Gio.BusType.SESSION).call_sync(*NOTES, 'Notify', GLib.Variant('(susssasa{sv}i)', ('Pixel OS', 0, 'dialog-warning', titre, GLib.markup_escape_text(phrase), gestes, {}, 0)),
                                                               None, Gio.DBusCallFlags.NONE, 5000, None).unpack()[0]
        except GLib.Error as e: print(f'Santé : {e.message}', flush=True); return  # réessayé demain
        ouverts[n], vus[cle] = commande, ici
    os.makedirs(CONFIG, exist_ok=True)
    with open(f'{MEMOIRE}.neuf', 'w', encoding='utf-8') as f: json.dump(vus, f, ensure_ascii=False)
    os.replace(f'{MEMOIRE}.neuf', MEMOIRE)


def clic(bus, _qui, _chemin, _interface, _signal, arguments):
    n, geste = arguments.unpack()
    if n not in ouverts: return
    commande = ouverts.pop(n)
    bus.call(*NOTES, 'CloseNotification', GLib.Variant('(u)', (n,)), None, Gio.DBusCallFlags.NONE, -1, None, None)
    if commande and geste == 'ouvre':
        try: Gio.Subprocess.new(commande, Gio.SubprocessFlags.STDOUT_SILENCE | Gio.SubprocessFlags.STDERR_SILENCE)
        except GLib.Error as e: print(f'Santé : {e.message}', flush=True)


def passe():
    au_calme(regarde, previent)
    return True


def commence():
    Gio.bus_get_sync(Gio.BusType.SESSION).signal_subscribe(NOTES[0], NOTES[2], 'ActionInvoked', NOTES[1], None, Gio.DBusSignalFlags.NONE, clic)
    GLib.timeout_add_seconds(120, lambda: passe() and False)  # après l'ouverture, quand le bureau est calme
    GLib.timeout_add_seconds(JOUR, passe)
    GLib.timeout_add_seconds(5, lambda: previent(memoire()) or True)
