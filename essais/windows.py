#!/usr/bin/env python3
"""Essaie « Récupérer depuis Windows » sur un faux disque : ni vrai NTFS, ni vrai udisks. Sort en erreur au premier souci."""
import json, os, shutil, signal, sqlite3, subprocess, sys, tempfile
depot = os.path.dirname(os.path.abspath(__file__)) + '/..'
t = tempfile.mkdtemp()
win, maison, outils = t + '/win', t + '/maison', t + '/bin'
marie, journal = win + '/Users/Marie Élise', t + '/journal'

def ecris(chemin, texte, mode=0o644):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, 'w') as f: f.write(texte)
    os.chmod(chemin, mode)
def lis(*c): return open(os.path.join(maison, *c)).read()
def etat(racine): return sorted((d, tuple(sorted(s)), tuple((f, os.lstat(f'{d}/{f}').st_mtime_ns) for f in sorted(fs))) for d, s, fs in os.walk(racine))

# Un compte avec de tout, un compte vide, un second compte
ecris(marie + '/Desktop/Été à la mer/photo 1.txt', 'plage')
ecris(marie + '/Desktop/desktop.ini', 'x'); ecris(marie + '/Desktop/Jeu.LNK', 'x')
ecris(marie + '/Documents/lettre.txt', 'de Windows')
ecris(marie + '/Documents/interdit.txt', 'illisible', 0)
ecris(marie + '/OneDrive - École/Documents/lettre.txt', 'de OneDrive')
ecris(marie + '/OneDrive - École/Images/vue.txt', 'image')
with open(marie + '/OneDrive - École/Images/en ligne.jpg', 'wb') as f: f.truncate(5_000_000)
os.symlink('unsupported reparse tag 0x9000001a', marie + '/OneDrive - École/Images/autre.jpg')
ecris(win + '/secret/hors.txt', 'hors du dossier')
os.symlink(win + '/secret', marie + '/Documents/Ma musique'); os.symlink(win + '/secret/hors.txt', marie + '/Documents/lien.txt')
os.symlink(win + '/Users/Marie Élise', win + '/Users/All Users')
os.makedirs(win + '/Users/Default/Documents')
ecris(win + '/Users/Paul/Music/air.txt', 'la la')
def chrome(*u): return json.dumps({'roots': {'bookmark_bar': {'children': [{'type': 'folder', 'name': 'Cuisine', 'children': [{'type': 'url', 'name': n, 'url': a} for n, a in u]}]}, 'other': {'children': []}}})
ecris(marie + '/AppData/Local/Google/Chrome/User Data/Default/Bookmarks', chrome(('Tarte', 'https://tarte.example/'), ('Piège', 'javascript:alert(1)')))
ecris(marie + '/AppData/Local/Microsoft/Edge/User Data/Default/Bookmarks', chrome(('Tarte', 'https://tarte.example/'), ('Soupe', 'https://soupe.example/')))
ecris(marie + '/AppData/Local/BraveSoftware/Brave-Browser/User Data/Default/Bookmarks', '{abîmé')
ff = marie + '/AppData/Roaming/Mozilla/Firefox/Profiles/a.default/places.sqlite'
ecris(ff, '')
b = sqlite3.connect(ff)
b.executescript('''CREATE TABLE moz_places(id, url); CREATE TABLE moz_bookmarks(id, type, fk, parent, position, title, guid);
INSERT INTO moz_places VALUES(1, 'https://train.example/'); INSERT INTO moz_bookmarks VALUES(1,2,NULL,0,0,'','root________'),(3,2,NULL,1,0,'toolbar','toolbar_____'),(5,2,NULL,3,0,'Voyages','x'),(6,1,1,5,0,'Trains','y');''')
b.close()

# Chez la personne : une lettre à elle, et les favoris belges
ecris(maison + '/Documents/lettre.txt', 'la mienne')
bm = maison + '/.config/BraveSoftware/Brave-Browser/Default/Bookmarks'
subprocess.run([sys.executable, '-B', depot + '/belgique/favoris.py', depot + '/belgique/favoris.txt', maison], check=True)
for f in ('bienvenue/pixel-os-windows', 'belgique/favoris.py'):  # « nobody » ne peut peut-être pas lire le dépôt
    os.makedirs(os.path.dirname(f'{t}/{f}'), exist_ok=True); shutil.copy(f'{depot}/{f}', f'{t}/{f}')

# De faux outils système ; sdz1 est un disque chiffré, sda9 une partition sans Windows
ecris(outils + '/lsblk', f'''#!/bin/sh\necho '{json.dumps({"blockdevices": [{"path": "/dev/sda", "fstype": None, "mountpoints": [None], "children": [
    {"path": "/dev/sda3", "fstype": "ntfs", "mountpoints": [None]}, {"path": "/dev/sda9", "fstype": "ntfs", "mountpoints": [None]}, {"path": "/dev/sdz1", "fstype": "BitLocker", "mountpoints": [None]}]}]})}'\n''', 0o755)
ecris(outils + '/udisksctl', f'''#!/bin/sh
echo "$*" >> {journal}
case "$*" in *ntfs3*) exit 1 ;; "mount "*sda3*) echo "Mounted /dev/sda3 at {win}" ;; "mount "*sda9*) echo "Mounted /dev/sda9 at {t}/bin" ;; esac\n''', 0o755)
ecris(outils + '/pgrep', f'#!/bin/sh\n[ -e {t}/brave ] && echo 1\n', 0o755)
ecris(outils + '/xdg-user-dir', '#!/bin/sh\necho "$HOME"\n', 0o755)  # non réglé : il faut nos noms français

qui = {}
if os.getuid() == 0:  # root lirait même le fichier interdit
    for d, _, fs in os.walk(t):
        for f in ('', *fs): os.chown(os.path.join(d, f), 65534, 65534, follow_symlinks=False)
    qui = dict(user=65534, group=65534, extra_groups=[])
os.chmod(t, 0o755)
def lance():
    return subprocess.Popen([sys.executable, '-B', t + '/bienvenue/pixel-os-windows'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                            env={**os.environ, 'HOME': maison, 'PATH': outils + ':' + os.environ['PATH'], 'LC_ALL': 'C.UTF-8'}, **qui)
def jusqua(p, *noms):
    vus = []
    for l in p.stdout:
        vus.append(json.loads(l))
        if vus[-1]['quoi'] in noms: return vus
    raise AssertionError(f'arrêté avant {noms}')
def demande(p, **choix): p.stdin.write(json.dumps(choix) + '\n'); p.stdin.flush(); return jusqua(p, 'bilan', 'brave', 'impossible')[-1]
def verifie(quoi, vu, voulu):
    print('✓' if vu == voulu else '✗', quoi)
    if vu != voulu: sys.exit(f'  vu    : {vu}\n  voulu : {voulu}')

try:
    avant = etat(win)
    p = lance()
    *comptes, pret = jusqua(p, 'pret')
    c = comptes[0]
    verifie('comptes trouvés, sans « Default » ni le lien « All Users »', [x['nom'] for x in comptes], ['Marie Élise', 'Paul'])
    verifie('BitLocker signalé, tous les disques ouverts', (pret['chiffres'], pret['refuses']), (1, 0))
    verifie('OneDrive compté avec le reste', {k: (d['fichiers'], d['enligne']) for k, d in c['dossiers'].items()}, {'bureau': (1, 0), 'documents': (3, 0), 'images': (1, 2)})
    verifie('favoris de trois navigateurs, sans « javascript: »', c['favoris'], 4)
    tout = dict(dossiers=[('0', k) for k in c['dossiers']], favoris=['0'])
    open(t + '/brave', 'w').close()
    verifie('Brave ouvert : rien ne part', (demande(p, **tout)['quoi'], os.path.exists(maison + '/Images')), ('brave', False))
    os.unlink(t + '/brave')
    r = demande(p, **tout)
    verifie('premier bilan', {k: r[k] for k in ('copies', 'deja', 'renommes', 'enligne', 'rates', 'favoris')}, dict(copies=4, deja=0, renommes=2, enligne=2, rates=1, favoris=3))
    verifie('le fichier de la personne est intact', lis('Documents', 'lettre.txt'), 'la mienne')
    verifie('les deux autres sont à côté', [lis('Documents', f'lettre (Windows{n}).txt') for n in ('', ' 2')], ['de Windows', 'de OneDrive'])
    verifie('rien d’autre : ni lien, ni jonction, ni morceau', sorted(f for d, _, fs in os.walk(maison) if '.config' not in d for f in fs),
            ['lettre (Windows 2).txt', 'lettre (Windows).txt', 'lettre.txt', 'photo 1.txt', 'vue.txt'])
    verifie('accents, espaces et date gardés', os.stat(maison + '/Bureau/Été à la mer/photo 1.txt').st_mtime_ns, os.stat(marie + '/Desktop/Été à la mer/photo 1.txt').st_mtime_ns)
    barre = json.load(open(bm))['roots']['bookmark_bar']['children']
    verifie('favoris rangés après les belges', (barre[0]['name'], barre[-1]['name'], [x['name'] for x in barre[-1]['children']]),
            ('01 - Identité et démarches', 'Favoris de Windows', ['Chrome (Marie Élise)', 'Edge (Marie Élise)', 'Firefox (Marie Élise)']))
    p.stdin.close(); p.wait()
    ordres = open(journal).read().splitlines()
    verifie('ouvert en lecture seule, refermé à la fin', (all(o.endswith('-o ro') for o in ordres if o.startswith('mount')), sorted(o.split()[-1] for o in ordres if o.startswith('unmount'))), (True, ['/dev/sda3', '/dev/sda9']))

    chez_moi = etat(maison + '/Documents'), open(bm).read()
    p = lance(); jusqua(p, 'pret'); r = demande(p, **tout)
    verifie('relance : aucun doublon', (r['copies'], r['deja'], r['favoris'], chez_moi == (etat(maison + '/Documents'), open(bm).read())), (0, 4, 0, True))

    # Un gros fichier, arrêté en route
    with open(win + '/Users/Paul/Music/long.bin', 'wb') as f:
        for _ in range(400): f.write(os.urandom(1 << 20))
    os.chmod(win + '/Users/Paul/Music/long.bin', 0o644)
    p.stdin.close(); p.wait()
    p = lance(); jusqua(p, 'pret')
    p.stdin.write(json.dumps({'dossiers': [('1', 'musique')]}) + '\n'); p.stdin.flush(); jusqua(p, 'avance')
    p.send_signal(signal.SIGTERM); p.wait()
    verifie('arrêt : pas de morceau laissé, disque refermé', ('long.bin' in os.listdir(maison + '/Musique'), '.pixel-os-recuperation' in os.listdir(maison + '/Musique'), open(journal).read().splitlines()[-1].split()[0]), (False, False, 'unmount'))
    p = lance(); jusqua(p, 'pret')
    verifie('reprise', demande(p, dossiers=[('1', 'musique')])['rates'], 0)
    p.stdin.close(); p.wait()
    os.unlink(win + '/Users/Paul/Music/long.bin')
    # « énorme » : un seul octet écrit, donc pas « en ligne », mais une taille que le disque ne peut pas recevoir
    with open(win + '/Users/Paul/Music/énorme.bin', 'wb') as f: f.write(b'x'); f.truncate(shutil.disk_usage(t).free + (1 << 30))
    p = lance(); jusqua(p, 'pret')
    verifie('pas assez de place : refus avant de copier', (demande(p, dossiers=[('1', 'musique')])['quoi'], os.path.exists(maison + '/Musique/énorme.bin')), ('impossible', False))
    p.stdin.close(); p.wait()
    os.unlink(win + '/Users/Paul/Music/énorme.bin')
    verifie('le disque de Windows n’a pas changé', [x for x in etat(win) if 'Music' not in x[0]], [x for x in avant if 'Music' not in x[0]])
finally: shutil.rmtree(t, ignore_errors=True)
