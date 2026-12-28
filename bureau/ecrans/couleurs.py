"""La couleur au choix de la personne, seule source de ses valeurs.
python3 couleurs.py DOSSIER : pour chaque couleur, NOM.sed (du turquoise de nos fichiers vers elle) et NOM.svg (sa pastille)."""

# (texte et traits en clair, en sombre, fond plein sous du texte blanc, son survol, choix en clair, en sombre)
COULEURS = {
    'turquoise': ('#0E7665', '#2FD3B8', '#0D6B5C', '#128371', '#CFEDE6', '#17493F'),
    'bleu': ('#1F5FA8', '#7DB5F5', '#1C5596', '#2468B5', '#D3E4F7', '#1D3F63'),
    'violet': ('#6B3FA0', '#C3A1F0', '#613891', '#7647AE', '#E6DAF5', '#432C62'),
    'rose': ('#A82C68', '#F59AC2', '#98275E', '#B5336F', '#F8DAE7', '#5E2341'),
    'rouge': ('#A8303A', '#FF9AA2', '#982B34', '#B53842', '#F8DADD', '#5E262C'),
    'orange': ('#94500F', '#F5B26B', '#864809', '#A05612', '#F8E3CC', '#55350F'),
    'vert': ('#2F7031', '#8FD492', '#2A652C', '#357C37', '#D8EDD9', '#234A25'),
    'gris': ('#4A5868', '#B9C6D3', '#435060', '#526173', '#DFE4EA', '#3A4552'),
}
# Les turquoises de nos fichiers, dans le même ordre
NOTRES = (('0E7665', '0A7C6A'), ('2FD3B8',), ('0D6B5C',), ('128371', '1B9581', '2BA791'), ('CFEDE6', '8CE5D5'), ('17493F', '1F5E55'))

if __name__ == '__main__':
    import pathlib, sys
    ou = pathlib.Path(sys.argv[1])
    for nom, valeurs in COULEURS.items():
        regles = '' if nom == 'turquoise' else ''.join(f's/#{n}/{v}/gI\n' for notres, v in zip(NOTRES, valeurs) for n in notres)
        (ou / f'{nom}.sed').write_text(regles)
        (ou / f'{nom}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96"><circle cx="48" cy="48" r="44" fill="{valeurs[3]}"/></svg>\n')
    (ou / 'liste').write_text(' '.join(COULEURS) + '\n')
