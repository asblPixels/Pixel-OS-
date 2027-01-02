"""La fiche de cet ordinateur, pour la page « À propos » des Réglages. Tout est lu ici, rien n'est envoyé.
Chaque réponse est un texte simple ; None : ce PC ne l'a pas ou ne le dit pas, et la ligne ne s'affiche pas."""
import glob, json, os, re, shlex, time
from centre import commande
from commun import lit

DMI = '/sys/class/dmi/id'
MOIS = 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
BIDON = re.compile(r'(to be filled|default string|system (manufacturer|product|version)|o\.?e\.?m|not (specified|applicable)|none|unknown|x+|0+|\W*)', re.I)


def virgule(n): return f'{n:.1f}'.replace('.', ',')
def taille(o): return f'{virgule(o / 1e12)} To' if o >= 1e12 else f'{o / 1e9:.0f} Go'
def jour(t):
    d = time.localtime(t)
    return f'{"1er" if d.tm_mday == 1 else d.tm_mday} {MOIS[d.tm_mon - 1]} {d.tm_year}'
def dmi(nom):
    """Ce que le fabricant a inscrit, ou '' s'il a laissé le texte d'usine."""
    v = lit(f'{DMI}/{nom}').strip()
    return '' if BIDON.match(v) and (BIDON.fullmatch(v) or re.match(r'(to be|default|system )', v, re.I)) else v


def modele():
    qui, quoi = dmi('sys_vendor'), dmi('product_name')
    if qui.upper() == 'LENOVO': quoi = ' '.join(x for x in (dmi('product_version'), f'({quoi})' if quoi else '') if x)  # le nom connu est dans la version
    if not quoi: qui, quoi = dmi('board_vendor'), dmi('board_name')
    return (quoi if quoi.lower().startswith(qui.lower()) else f'{qui} {quoi}').strip() or None


def genre():
    n = lit(f'{DMI}/chassis_type').strip()
    return 'Portable' if n in ('8', '9', '10', '14', '31', '32') else 'Tout-en-un' if n == '13' else 'Ordinateur de bureau' if n in ('3', '4', '5', '6', '7', '15', '16', '35', '36') else None


def bios():
    d = re.fullmatch(r'(\d\d)/(\d\d)/(\d{4})', dmi('bios_date'))
    return ', '.join(x for x in (dmi('bios_version'), f'du {d[2]}/{d[1]}/{d[3]}' if d else '') if x) or None


def coeurs():
    vrais, fils = set(), 0
    for bloc in lit('/proc/cpuinfo').split('\n\n'):
        c = dict(re.findall(r'^([^\t:]+?)\s*: (.*)$', bloc, re.M))
        if 'processor' in c: fils += 1; vrais.add((c.get('physical id'), c.get('core id', c['processor'])))
    if not fils: return None
    f = lit('/sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq').strip()
    return f'{len(vrais)} cœur{"s" * (len(vrais) > 1)}' + (f', {fils} tâches à la fois' if fils > len(vrais) else '') + (f', {virgule(int(f) / 1e6)} GHz au plus' if f.isdigit() else '')


def memoire_prise():
    m = dict(re.findall(r'^(\w+):\s+(\d+)', lit('/proc/meminfo'), re.M))
    if 'MemAvailable' not in m: return None
    return f'{virgule((int(m["MemTotal"]) - int(m["MemAvailable"])) / 1048576)} Go en ce moment'


def cartes():
    """Ce qui est branché à l'intérieur : {genre : noms}, avec le pilote qui s'en occupe."""
    r = {}
    for l in (commande('lspci', '-Dmm') or '').split('\n'):
        try: place, classe, qui, quoi = shlex.split(l)[:4]
        except ValueError: continue
        cle = 'graphique' if re.match(r'VGA|3D|Display', classe) else 'carte_son' if classe.startswith(('Audio', 'Multimedia audio')) else 'carte_reseau' if classe.startswith(('Network', 'Ethernet')) else ''
        if not cle: continue
        court = re.search(r'\[([^\]]+)\]', qui)
        qui = court[1].split('/')[0] if court else re.sub(r',? (Corporation|Corp\.?|Co\..*|Inc\.?|Ltd\.?|Semiconductor.*|Technology.*|Limited).*', '', qui)
        joli = re.search(r'\[([^\]]+)\]', quoi) if cle == 'graphique' else None
        pilote = lien(f'/sys/bus/pci/devices/{place}/driver')
        r.setdefault(cle, []).append(f'{qui} {joli[1] if joli else quoi}' + (f' (pilote {pilote})' if pilote else ''))
    return {c: '\n'.join(v) for c, v in r.items()}


def lien(chemin):
    try: return os.path.basename(os.readlink(chemin))
    except OSError: return ''


def disques():
    try: l = json.loads(commande('lsblk', '-Jbdo', 'NAME,MODEL,SIZE,ROTA,TRAN,TYPE,RM') or '')['blockdevices']
    except (ValueError, KeyError): return None
    r = []
    for d in l:
        if d['type'] != 'disk' or d['name'].startswith(('zram', 'nbd')) or int(d['size'] or 0) < 1e9: continue
        sorte = 'externe' if d['tran'] == 'usb' or d['rm'] in (True, '1') else 'NVMe' if d['tran'] == 'nvme' else 'disque dur' if d['rota'] in (True, '1') else 'SSD'
        r.append(f'{(d["model"] or "Disque").strip()}, {taille(int(d["size"]))}, {sorte}')
    return '\n'.join(r) or None


def chiffre():
    racine = (commande('findmnt', '-nvo', 'SOURCE', '/') or '').strip()
    t = commande('lsblk', '-snro', 'TYPE', racine) if racine.startswith('/dev/') else None
    return None if not t else 'Oui, votre mot de passe le protège' if 'crypt' in t.split() else 'Non'


def ecran():
    r = []
    for l in (commande('xrandr', '--current') or '').split('\n'):
        m = re.match(r'\S+ connected.*?(\d+)x(\d+)\+', l)
        if not m: continue
        mm = re.search(r'(\d+)mm x (\d+)mm', l)
        pouces = (int(mm[1]) ** 2 + int(mm[2]) ** 2) ** .5 / 25.4 if mm else 0
        r.append(f'{m[1]} × {m[2]} points' + (f', {virgule(pouces)} pouces' if pouces > 5 else ''))
    return '\n'.join(r) or None


def batterie():
    """La charge et l'usure. Celle d'une souris ou d'un casque ne compte pas."""
    for b in sorted(glob.glob('/sys/class/power_supply/*')):
        if lit(f'{b}/type').strip() != 'Battery' or lit(f'{b}/scope').strip() == 'Device': continue
        r, c = {}, lit(f'{b}/capacity').strip()
        if c: r['batterie'] = f'{c} %' + {'Charging': ', en charge', 'Discharging': ', sur batterie', 'Full': ', pleine', 'Not charging': ', branchée'}.get(lit(f'{b}/status').strip(), '')
        for n in ('energy', 'charge'):
            plein, neuf = (lit(f'{b}/{n}_{x}').strip() for x in ('full', 'full_design'))
            if plein.isdigit() and neuf.isdigit() and int(neuf):
                r['usure'] = f'{min(100, round(100 * int(plein) / int(neuf)))} % de sa capacité d’origine'
                break
        tours = lit(f'{b}/cycle_count').strip()
        if 'usure' in r and tours.isdigit() and int(tours): r['usure'] += f', {tours} cycles'
        return r
    return {}


def reseau():
    """Par où passe Internet. « route get » lit la table de cet ordinateur : rien ne sort."""
    r = {}
    try: route = json.loads(commande('ip', '-j', 'route', 'get', '1.1.1.1') or '')[0]
    except (ValueError, IndexError): route = {}
    if route.get('dev'):
        nom = (commande('nmcli', '-g', 'GENERAL.CONNECTION', 'device', 'show', route['dev']) or '').strip().replace('\\:', ':')
        r['connexion'] = ('Wi-Fi' if os.path.isdir(f'/sys/class/net/{route["dev"]}/wireless') else 'Câble' if route['dev'].startswith('e') else 'Autre') + (f' : {nom}' if nom else '')
        r['ip'] = route.get('prefsrc')
    else: r['connexion'] = 'Pas de connexion'
    macs = [f'{"Wi-Fi" if os.path.isdir(f"{d}/wireless") else "Câble"} : {lit(f"{d}/address").strip().upper()}' for d in sorted(glob.glob('/sys/class/net/*')) if os.path.exists(f'{d}/device')]
    r['mac'] = '\n'.join(macs)
    return r


def amorce():
    if not os.path.isdir('/sys/firmware/efi'): return 'BIOS classique'
    s = commande('mokutil', '--sb-state') or ''
    return 'UEFI' + (', démarrage sécurisé activé' if 'enabled' in s else ', démarrage sécurisé désactivé' if 'disabled' in s else '')


def allume():
    s = float((lit('/proc/uptime') or '0').split()[0])
    j, h, m = int(s // 86400), int(s % 86400 // 3600), int(s % 3600 // 60)
    return f'{j} jour{"s" * (j > 1)} et {h} h' if j else f'{h} h {m:02}' if h else f'{m} min'


def installe():
    t = (commande('stat', '-c', '%W', '/') or '').strip()  # 0 : depuis la clé USB, rien n'est installé
    return jour(int(t)) if t.isdigit() and int(t) > 1e9 else None


def dernier_logiciel():
    try: return jour(os.stat('/var/lib/dpkg/status').st_mtime)
    except OSError: return None


def bureau():
    v = re.match(r'[\d.]+\d', commande('dpkg-query', '-Wf', '${Version}', 'lxqt-session') or '')
    return f'LXQt {v[0]}' if v else None


def fiche():
    r = dict(modele=modele(), genre=genre(), bios=bios(), coeurs=coeurs(), memoire_prise=memoire_prise(), disques=disques(), chiffre=chiffre(), dalle=ecran(),
             amorce=amorce(), allume=allume(), installe=installe(), dernier=dernier_logiciel(), bureau=bureau(), noyau=f'Linux {os.uname().release}',
             debian=f'Debian {lit("/etc/debian_version").strip()}', **cartes(), **batterie(), **reseau())
    return {c: v for c, v in r.items() if v}
