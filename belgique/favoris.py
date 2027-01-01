#!/usr/bin/env python3
"""Ajoute les favoris belges à Brave : favoris.py favoris.txt DOSSIER_PERSONNEL. Ne touche pas aux favoris déjà là.
Sert aussi à « Récupérer depuis Windows » (bienvenue/pixel-os-windows)."""
import json, os, sys, time, uuid


class Brave:
    """Les favoris de Brave, pour un dossier personnel. Brave doit être fermé : ouvert, il réécrirait les siens par-dessus."""
    def __init__(self, maison):
        self.base = os.path.join(maison, '.config/BraveSoftware/Brave-Browser')
        self.fichier = self.base + '/Default/Bookmarks'
        self.date = str(int((time.time() + 11644473600) * 1e6))  # Chromium compte depuis 1601
        try:
            with open(self.fichier, encoding='utf-8') as f: self.tout = json.load(f)
        except FileNotFoundError:
            self.tout = {'version': 1, 'roots': {'bookmark_bar': self.dossier('Barre de favoris'), 'other': self.dossier('Autres favoris'), 'synced': self.dossier('Favoris sur mobile')}}
        self.racines = [self.tout['roots'][r] for r in ('bookmark_bar', 'other', 'synced')]
        self.barre = self.racines[0]['children']

    def dossier(self, nom):
        return {'type': 'folder', 'name': nom, 'guid': str(uuid.uuid4()), 'date_added': self.date, 'date_modified': '0', 'children': []}

    def favori(self, nom, url):
        return {'type': 'url', 'name': nom, 'url': url, 'guid': str(uuid.uuid4()), 'date_added': self.date}

    def adresses(self, e=None):
        """Toutes les adresses déjà dans Brave, où qu'elles soient rangées."""
        enfants = self.racines if e is None else e.get('children', ())
        return {x['url'] for x in enfants if 'url' in x}.union(*(self.adresses(x) for x in enfants if 'children' in x))

    def fusionne(self, cible, ajouts, connues):
        """Range [(nom, adresse ou liste)] sans doubler ni une adresse, ni un dossier. Rend le nombre de favoris ajoutés."""
        n = 0
        for nom, quoi in ajouts:
            if isinstance(quoi, str):
                if quoi in connues: continue
                connues.add(quoi)
                cible.append(self.favori(nom, quoi))
                n += 1
                continue
            d = next((x for x in cible if 'children' in x and x['name'] == nom), None)
            neuf = d is None
            if neuf: d = self.dossier(nom)
            plus = self.fusionne(d['children'], quoi, connues)
            if neuf and plus: cible.append(d)
            n += plus
        return n

    def ecrit(self):
        self.tout.pop('checksum', None)  # Brave le recalcule
        numero = 0
        def numerote(e):
            nonlocal numero; numero += 1; e['id'] = str(numero)
            for x in e.get('children', ()): numerote(x)
        for r in self.racines: numerote(r)
        os.makedirs(os.path.dirname(self.fichier), mode=0o700, exist_ok=True)
        with open(self.fichier + '.nouveau', 'w', encoding='utf-8') as f: json.dump(self.tout, f, ensure_ascii=False)
        os.chmod(self.fichier + '.nouveau', 0o600)
        os.replace(self.fichier + '.nouveau', self.fichier)

    def montre_barre(self):
        """La barre de favoris reste visible sur tous les sites. Une seule fois, et sauf si l'utilisateur a déjà choisi."""
        p = self.base + '/Default/Preferences'
        try:
            with open(p, encoding='utf-8') as f: reglages = json.load(f)
        except (FileNotFoundError, ValueError): return  # jamais ouvert : initial_preferences s'en charge
        if 'show_on_all_tabs' in reglages.setdefault('bookmark_bar', {}): return
        reglages['bookmark_bar']['show_on_all_tabs'] = True
        with open(p + '.nouveau', 'w', encoding='utf-8') as f: json.dump(reglages, f, ensure_ascii=False)
        os.chmod(p + '.nouveau', 0o600)
        os.replace(p + '.nouveau', p)


def belges(liste, maison):
    fait = os.path.join(maison, '.config/BraveSoftware/Brave-Browser/pixel-os-favoris')
    deja = ''
    if os.path.exists(fait):  # une seule fois : un dossier supprimé ne revient pas
        with open(fait) as f: deja = f.read()
        if 'barre' in deja: return
    brave = Brave(maison)
    if not os.path.exists(fait):
        rayons = {}
        with open(liste, encoding='utf-8') as f:
            for ligne in f:
                if ligne.startswith('#') or not ligne.strip(): continue
                rayon, nom, url = ligne.rstrip('\n').split('|')
                rayons.setdefault(rayon, brave.dossier(rayon))['children'].append(brave.favori(nom, url))
        brave.barre += rayons.values()
        brave.ecrit()
    brave.montre_barre()
    with open(fait, 'w') as f: f.write('barre\n')


if __name__ == '__main__': belges(*sys.argv[1:])
