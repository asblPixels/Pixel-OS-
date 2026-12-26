[Documentation de Pixel OS](../README.md) › **Contribuer**

# Contribuer

<sub>ASBL Pixel's · Dernière mise à jour : décembre 2026</sub>

**Contenu**

- [Essayer sur un vrai ordinateur](#essayer-sur-un-vrai-ordinateur)
- [Signaler un problème](#signaler-un-problème)
- [Améliorer la documentation](#améliorer-la-documentation)
- [Proposer du code](#proposer-du-code)

Essayer, signaler, traduire, coder : toute aide compte, même sans savoir programmer.

## Essayer sur un vrai ordinateur

C'est l'aide la plus utile aujourd'hui. Prenez un PC sans données importantes, installez Pixel OS, puis dites-nous ce qui marche : Wi-Fi, son, veille, batterie, imprimante, scanner.

## Signaler un problème

[Ouvrez une fiche sur GitHub](https://github.com/asblPixels/Pixel-OS-/issues/new) ou écrivez à [infos@asblpixels.be](mailto:infos@asblpixels.be), avec :

- la version de Pixel OS et le modèle de l'ordinateur ;
- ce que vous avez fait, ce que vous attendiez, ce qui s'est passé ;
- une photo ou une capture d'écran.

Ne joignez ni mot de passe ni document personnel.

## Améliorer la documentation

Chaque page a un lien « Corriger cette page ». Nos règles : une idée par phrase, des mots de tous les jours, le geste avant l'explication, et rien qui n'ait été vérifié.

## Proposer du code

1. Copiez le dépôt et créez une branche.
2. Gardez le changement petit. Les scripts sont en `sh`, commentés en français.
3. Vérifiez-les avec `shellcheck`.
4. Essayez sur une Debian 13 dans un PC virtuel, jamais d'abord sur votre ordinateur.
5. Tout ce qu'un `installer.sh` ajoute doit partir avec `--retirer`.
6. Ouvrez une « pull request » qui dit ce que vous avez essayé.

Votre travail est publié sous [GNU GPL version 3](../LICENSE), comme le reste.

---

Envie d'aider ? [Corrigez cette page](https://github.com/asblPixels/Pixel-OS-/edit/main/docs/contribuer.md), [signalez une erreur](contribuer.md#signaler-un-problème) ou voyez [comment contribuer](contribuer.md).
