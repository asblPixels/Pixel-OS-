#!/usr/bin/env python3
"""Écrit docs/licences.md : licence et auteurs de chaque paquet d'un Pixel OS installé.
Usage : python3 docs/licences.py [racine du système, / par défaut] > docs/licences.md"""
import re, sys
from collections import Counter, defaultdict
from pathlib import Path

racine = Path(sys.argv[1] if len(sys.argv) > 1 else '/')
# Paquets sans fichier « copyright » (Plume, Brave) ou que le script lirait mal : relevés à la main.
connus = {'plume': ('MIT', "Pixel's ASBL", 'https://github.com/asblPixels/Plume'),
          'brave-browser': ('MPL-2.0', 'Brave Software et contributeurs ; Chromium : The Chromium Authors', 'https://github.com/brave/brave-browser'),
          'brave-keyring': ('Fichiers de clé et de dépôt de Brave, sans licence indiquée', 'Brave Software'),
          'eid-archive': ('Fichiers de clé et de dépôt de l’eID, sans licence indiquée', 'SPF Stratégie et Appui (BOSA)', 'https://eid.belgium.be/'),
          'intel-microcode': ('Licence de redistribution binaire d’Intel ; GPL-2 pour les outils de l’emballage Debian', 'Intel Corporation'),
          'amd64-microcode': ('Licences de redistribution binaire d’AMD', 'Advanced Micro Devices, Inc.'),
          'zip': ('Info-ZIP', 'Info-ZIP', 'https://infozip.sourceforge.net'),
          'unzip': ('Info-ZIP', 'Info-ZIP', 'https://infozip.sourceforge.net'),
          'libmodplug1': ('domaine public', 'Olivier Lapicque, Kenton Varda, Konstanty Bialkowski et d’autres')}
textes = [('Apache-2.0', r'Apache License,? *Version 2'), ('MPL-2.0', r'Mozilla Public License[^.]{0,40}2\.0'), ('OFL-1.1', r'SIL Open Font'),
          ('MIT/X11', r'Permission is hereby granted, free of charge|Permission to use, copy, modify'), ('BSD', r'Redistribution and use in source and binary'),
          ('Artistic', r'Artistic License'), ('GPL', r'GNU General Public License'), ('LGPL', r'GNU (?:Lesser|Library) General Public'),
          ('domaine public', r'public domain')]

def champs(bloc):
    d, cle = {}, None
    for l in bloc.split('\n'):
        if m := re.match(r'([A-Za-z][\w-]*):\s*(.*)', l): cle = m[1].lower(); d.setdefault(cle, m[2])
        elif cle and l[:1] in ' \t': d[cle] += '\n' + l.strip()
    return d

def uniques(l): return list(dict.fromkeys(x for x in l if x))

def auteurs(t):
    noms = []
    for l in t.split('\n'):
        l = re.sub(r'<[^>]*>|\([cC]\)|©|[Cc]opyright:?|\S+@\S+|https?://\S+', '', l)
        l = re.sub(r'^[\s\d,\-–:;.]*(?:present\b)?[\s,.:]*', '', l).strip(' ,.;*')
        if re.search(r'[^\W\d_]{2}', l) and len(l) < 90: noms.append(l)
    noms = uniques(noms)
    return ', '.join(noms[:4]) + (' et d’autres' if len(noms) > 4 else '')

def lit(paquet):
    if paquet in connus: return connus[paquet][:2]
    f = racine / 'usr/share/doc' / paquet / 'copyright'
    try: t = f.read_text(errors='replace')
    except OSError: return '', ''
    if re.search(r'^Format(?:-Specification)?:', t, re.M):
        blocs = [champs(b) for b in re.split(r'\n\s*\n', t)]
        fichiers = [b for b in blocs if 'files' in b]
        tout = next((b for b in fichiers if b['files'].split()[:1] == ['*']), fichiers[0] if fichiers else {})
        lic = uniques(b['license'].split('\n')[0].strip() for b in [tout] + fichiers + blocs if 'license' in b)
        if lic: return ' ; '.join(lic), auteurs(tout.get('copyright', ''))
    lic = uniques(m.rstrip('.') for m in re.findall(r'/usr/share/common-licenses/([\w.+-]+)', t))
    lic += [n for n, r in textes if re.search(r, re.sub(r'\s+', ' ', t)) and not any(x.startswith(n.split('-')[0]) for x in lic)]
    qui = auteurs('\n'.join(re.findall(r'(?im)^.*(?:copyright|©)\s*(?:\(c\)|©|:)?\s*\d{4}.*$', t)))
    return ' ; '.join(lic), qui

sources = defaultdict(lambda: {'paquets': [], 'lic': [], 'qui': [], 'site': '', 'prive': False})
for bloc in re.split(r'\n\s*\n', (racine / 'var/lib/dpkg/status').read_text()):
    p = champs(bloc)
    if p.get('status') != 'install ok installed': continue
    nom = p['package']; s = sources[p.get('source', nom).split()[0]]
    lic, qui = lit(nom)
    s['paquets'].append(nom); s['prive'] |= p.get('section', '').startswith('non-free'); s['lic'].append(lic); s['qui'].append(qui)
    s['site'] = (connus.get(nom, ()) + ('', '', ''))[2 if len(connus.get(nom, ())) == 3 else -1] or p.get('homepage', '') or s['site']

propre = lambda t: t.replace('|', '\\|').replace('<', '&lt;').replace('\n', ' ')
inconnus = [n for n, s in sources.items() if not any(s['lic'])]
total = sum(len(s['paquets']) for s in sources.values())
print(f"""# Licences des logiciels de Pixel OS

Pixel OS installe **{total} paquets**, issus de **{len(sources)} projets**. Les voici tous, avec leurs auteurs et leurs licences. Merci à chacun.

Cette liste est produite par `docs/licences.py` à partir des fichiers fournis avec chaque paquet. Elle les résume, elle ne les remplace pas : seul le texte d'origine fait foi. Sur un ordinateur Pixel OS, il se trouve dans `/usr/share/doc/<paquet>/copyright`, et les licences les plus courantes dans `/usr/share/common-licenses/`.

La première licence citée est en général celle de l'essentiel du projet. Les suivantes concernent certains de ses fichiers. **Non libre** : micrologiciels et outils que Debian range à part ; ils sont redistribuables, mais sans code source ou avec des restrictions. Selon la carte graphique, le pilote NVIDIA (licence propriétaire de NVIDIA) peut s'ajouter à l'installation.

| Projet | Auteurs | Licences | Paquets installés |
|---|---|---|---|""")
for nom in sorted(sources, key=str.lower):
    s = sources[nom]
    lien = f"[{nom}]({s['site']})" if s['site'].startswith('http') else nom
    lic = uniques(x for l in s['lic'] for x in l.split(' ; '))
    if s['prive']: lic.insert(0, '**non libre**')
    print(f"| {lien} | {propre(next((q for q in s['qui'] if q), '')) or 'Voir le paquet'} | {propre(', '.join(lic)) or 'À lire dans le paquet'} | {', '.join(sorted(s['paquets']))} |")
print(f'{total} paquets, {len(sources)} projets, sans licence résumée : {inconnus}', file=sys.stderr)
