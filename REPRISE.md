# Reprise

À lire seul en début de session. Une page au plus : on remplace, on n'ajoute pas.

## Maintenant (2 janvier 2027)

- Publiée : 0.9.8.2. Dans `main`, à publier : 0.9.8.3. Prête sur la branche `version-1.0` : la **1.0** (README et captures refaits, notes, numéro).
- Attendu du président : publier la 0.9.8.3, la valider sur son PC, puis accord pour fusionner `version-1.0`. La 1.0 sortie et sa clé prête, effacer les anciennes versions qu'il aura confirmées, jamais leurs étiquettes git : elles gardent le code de chaque version.
- Ensuite : 1. mesurer la lenteur sur le PC concerné ; 2. essais sur vrai matériel (Pixstyle, carte d'identité, Windows) ; 3. clé des mises à jour signées, créée par le président seul.

## Déjà fait, à ne pas refaire

- Pixstyle, trois familles d'icônes, corbeille, sons, dock qui grossit : codés et vus en session, effets riches et légers.
- Bouton Pix (`pix.svg`) dans toutes les barres ; Windows 11 et Prisme partagent la barre flottante et l'accueil à cartes, comme les maquettes : vus en session.
- Page « À propos » des Réglages : faite, à voir sur un vrai PC (batterie, numéro de série, cartes).
- Clavier à l'écran : thème Onboard à notre style, vu dans six apparences.
- Double-clic sur la barre, « Capturer l'écran » absent de la grille, coins noirs : corrigés.
- Vitesse mesurée : menus 30 à 220 ms, apparence 2 s environ. Rien à gagner là sans mesure sur un vrai PC lent.

## Où chercher

| Sujet | Fichier |
|---|---|
| Changer d'apparence, de thème, d'icônes | `bureau/pixel-os` |
| Fenêtres communes, verre, sons | `bureau/ecrans/commun.py` |
| Accueil ; celui de Pixstyle | `bureau/ecrans/accueil.py` ; `scene.py` |
| Icônes | `bureau/ecrans/familles.py`, `formes.py`, `icones.py` |
| Réglages ; fiche « À propos » | `bureau/ecrans/reglages.py` (`RANGS`, `plan_*`) ; `infos.py` |
| Clavier à l'écran | `bureau/clavier/`, fonction `clavier` de `bureau/pixel-os` |
| Pose des fichiers et des thèmes | `bureau/installer.sh` |
| Barres, couleurs des effets | `bureau/apparences/`, `bureau/xdg/picom.conf` |

## Vérifier

- Toujours : `essais/controle.sh`, quelques secondes, aussi lancé par GitHub.
- Si l'affichage change : `essais/bureau.sh`, seulement l'écran touché, une photo.
- Un essai précis : `grep` dans `SUIVI.md`, jamais tout le fichier.
