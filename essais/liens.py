#!/usr/bin/env python3
"""Vérifie les liens entre les pages de la documentation. Sort en erreur s'il en manque un."""
import glob, os, re, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')

def ancre(titre):
    titre = re.sub(r'\[([^]]*)\]\([^)]*\)', r'\1', titre)
    return re.sub(r'[^\w\- ]', '', titre.strip().lower()).replace(' ', '-')

pages = ['README.md', 'SUIVI.md'] + glob.glob('docs/*.md')
ancres = {p: {ancre(t) for t in re.findall(r'^#+ (.*)$', re.sub(r'```.*?```', '', open(p).read(), flags=re.S), re.M)} for p in pages}
total, faux = 0, 0
for p in pages:
    if p == 'docs/licences.md': continue
    for a, b in re.findall(r'\]\(([^)\s]+)\)|(?:src|href)="([^"]+)"', open(p).read()):
        lien = a or b
        if re.match(r'https?:|mailto|tel', lien): continue
        total += 1
        fichier, _, cible = lien.partition('#')
        f = os.path.normpath(os.path.join(os.path.dirname(p), fichier)) if fichier else p
        if not os.path.exists(f) or (cible and cible not in ancres.get(f, ())): print('Lien cassé :', p, lien); faux += 1
accueil = open('README.md').read()
for l in open('belgique/favoris.txt'):  # la liste de l'accueil doit suivre celle de Brave
    if l[0] != '#' and l.strip() and '[{1}]({2})'.format(*l.strip().split('|')) not in accueil: print('Favori absent de README.md :', l.strip()); faux += 1
print(total, 'liens,', faux, 'cassés'); sys.exit(faux > 0)
