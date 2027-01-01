#!/usr/bin/env python3
"""Ajoute les favoris belges à Brave : favoris.py favoris.txt DOSSIER_PERSONNEL. Ne touche pas aux favoris déjà là."""
import json, os, sys, time, uuid

liste, maison = sys.argv[1:]
brave = os.path.join(maison, '.config/BraveSoftware/Brave-Browser')
fichier, fait = brave + '/Default/Bookmarks', brave + '/pixel-os-favoris'

def montre_barre():
    """La barre de favoris reste visible sur tous les sites. Une seule fois, et sauf si l'utilisateur a déjà choisi."""
    p = brave + '/Default/Preferences'
    try:
        with open(p, encoding='utf-8') as f: reglages = json.load(f)
    except (FileNotFoundError, ValueError): return  # jamais ouvert : initial_preferences s'en charge
    if 'show_on_all_tabs' in reglages.setdefault('bookmark_bar', {}): return
    reglages['bookmark_bar']['show_on_all_tabs'] = True
    with open(p + '.nouveau', 'w', encoding='utf-8') as f: json.dump(reglages, f, ensure_ascii=False)
    os.chmod(p + '.nouveau', 0o600)
    os.replace(p + '.nouveau', p)

def note():
    with open(fait, 'w') as f: f.write('barre\n')

if os.path.exists(fait):  # une seule fois : un dossier supprimé ne revient pas
    with open(fait) as f: deja = f.read()
    if 'barre' not in deja: montre_barre(); note()
    sys.exit()
date = str(int((time.time() + 11644473600) * 1e6))  # Chromium compte depuis 1601

def dossier(nom, contenu=()):
    return {'type': 'folder', 'name': nom, 'guid': str(uuid.uuid4()), 'date_added': date, 'date_modified': '0', 'children': list(contenu)}

try:
    with open(fichier, encoding='utf-8') as f: favoris = json.load(f)
except FileNotFoundError:
    favoris = {'version': 1, 'roots': {'bookmark_bar': dossier('Barre de favoris'), 'other': dossier('Autres favoris'), 'synced': dossier('Favoris sur mobile')}}
belges = {}
with open(liste, encoding='utf-8') as f:
    for ligne in f:
        if ligne.startswith('#') or not ligne.strip(): continue
        rayon, nom, url = ligne.rstrip('\n').split('|')
        belges.setdefault(rayon, dossier(rayon))['children'].append(
            {'type': 'url', 'name': nom, 'url': url, 'guid': str(uuid.uuid4()), 'date_added': date})
favoris['roots']['bookmark_bar']['children'] += belges.values()
favoris.pop('checksum', None)  # Brave le recalcule

numero = 0
def numerote(e):
    global numero; numero += 1; e['id'] = str(numero)
    for x in e.get('children', ()): numerote(x)
for racine in ('bookmark_bar', 'other', 'synced'): numerote(favoris['roots'][racine])

os.makedirs(os.path.dirname(fichier), mode=0o700, exist_ok=True)
with open(fichier + '.nouveau', 'w', encoding='utf-8') as f: json.dump(favoris, f, ensure_ascii=False)
os.replace(fichier + '.nouveau', fichier)
montre_barre()
note()
