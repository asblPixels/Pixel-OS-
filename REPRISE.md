# Reprise

À lire seul en début de session. Une page au plus : on remplace, on n'ajoute pas.

## Maintenant (2 janvier 2027)

- Publiée : 0.9.8.1. En attente : **0.9.8.2**, fusionnée dans `main` (n° 54), pas encore publiée.
- Attendu du président : publication par lien prérempli ; fusion de la branche `a-propos` avant de publier (page « À propos », cette fiche, `essais/bureau.sh` ; contient `reprise`).
- Ensuite : 1. mesurer la lenteur sur le PC concerné ; 2. essais sur vrai matériel (Pixstyle, carte d'identité, Windows) ; 3. clé des mises à jour signées, créée par le président seul.

## Déjà fait, à ne pas refaire

- Pixstyle, trois familles d'icônes, corbeille, sons, dock qui grossit : codés et vus en session, effets riches et légers.
- Page « À propos » des Réglages : faite, à voir sur un vrai PC (batterie, numéro de série, cartes).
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
| Pose des fichiers et des thèmes | `bureau/installer.sh` |
| Barres, couleurs des effets | `bureau/apparences/`, `bureau/xdg/picom.conf` |

## Vérifier

- Toujours : `essais/controle.sh`, quelques secondes, aussi lancé par GitHub.
- Si l'affichage change : `essais/bureau.sh`, seulement l'écran touché, une photo.
- Un essai précis : `grep` dans `SUIVI.md`, jamais tout le fichier.
