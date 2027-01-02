#!/usr/bin/env python3
"""Construit les pages des Réglages de chaque habillage, sans écran : une page mal nommée les empêchait de s'ouvrir (0.9.7.1)."""
import ast, pathlib

source = (pathlib.Path(__file__).parent.parent / 'bureau/ecrans/reglages.py').read_text(encoding='utf-8')
plans = [f.name for f in ast.parse(source).body if isinstance(f, ast.FunctionDef) and f.name.startswith('plan_')]
garde = [b for b in ast.parse(source).body if getattr(b, 'name', '') in ('P', 'pages', *plans)]
d = {c: c for c in 'BLEU CIEL ENCRE GRIS ORANGE ROSE ROUGE VERT VIOLET'.split()}
exec(compile(ast.Module(garde, []), 'reglages.py', 'exec'), d)
rangs = next(b for b in ast.parse(source).body if isinstance(b, ast.Assign) and b.targets[0].id == 'RANGS')
connus = {c.value for c in rangs.value.keys}


def regarde(page):
    for _, rs in page.groupes:
        for r in rs: regarde(r) if isinstance(r, d['P']) else connus.__contains__(r) or exit(f'{page.nom} : réglage inconnu « {r} »')


for p in plans:
    for groupe in d[p]():
        for page in groupe: regarde(page)
# Chaque logiciel a sa place dans la grille « Applications » : « Capturer l'écran » y manquait (0.9.8.1).
def tableau(fichier, nom):
    arbre = ast.parse((pathlib.Path(__file__).parent.parent / 'bureau/ecrans' / fichier).read_text(encoding='utf-8'))
    return next(b.value for b in arbre.body if isinstance(b, ast.Assign) and getattr(b.targets[0], 'id', '') == nom)


oublies = {c.value for c in tableau('logiciels.py', 'LOGICIELS').keys} - {i for _, ids in ast.literal_eval(tableau('accueil.py', 'GROUPES')) for i in ids}
if oublies: exit(f'Absents de la grille « Applications » : {oublies}')
print(f'{len(plans)} habillages, {len(connus)} réglages : toutes les pages se construisent')
