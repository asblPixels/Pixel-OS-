# Pixel Duo

- **Sous Windows** : installe Pixel OS à côté de Windows, sans clé USB. C'est l'objet de cette page.
- **Sous Debian et Pixel OS** : fabrique la clé USB de Pixel OS. Voir [debian/](debian/README.md).

> **Version 0.1.1, fonctionnelle.** Elle corrige l'arrêt sur l'écran `grub>` au redémarrage : ne gardez pas la 0.1.0. Sauvegardez toujours vos fichiers avant de commencer, et notez votre clé de récupération BitLocker.

## Ce qu'il faut

- Windows 10 (1803 ou plus récent) ou Windows 11
- Un PC en mode UEFI avec un disque GPT. Les PC en ancien BIOS demandent une clé USB
- Environ 47 Go libres sur C: (30 Go pour Pixel OS, 8 Go pour l'installateur, 8 Go gardés pour Windows)
- Internet, pour télécharger Pixel OS (2 Go), ou le fichier `pixel-os.iso` déjà sur le PC

## Comment faire

1. Ouvrez `Pixel-Duo.exe`. Windows peut afficher un avertissement, car le fichier n'est pas signé : « Informations complémentaires », puis « Exécuter quand même ».
2. Choisissez la taille en glissant la barre, puis « Installer » et « Démarrer ».
3. Redémarrez. Pix installe Pixel OS tout seul.
4. À chaque démarrage, choisissez Pixel OS ou Windows.
5. De retour dans Windows, rouvrez Pixel Duo : il retire l'installateur et rend sa place.

Avant l'étape 3, « Tout annuler » remet le disque comme avant.

## Ce que Pixel Duo change par rapport à hop

- Il ne propose que Pixel OS, en français.
- L'image Pixel OS 0.9.5 ne sait installer que depuis une clé : elle écarte le disque de démarrage, donc celui de Windows. `engine/Installe.ps1` remplace son script par une version qui n'utilise que la place libérée et ne propose jamais d'effacer.
- Une image dont le script est inconnu est refusée avant de toucher au disque.

Quelques messages d'erreur rares sont encore en anglais.

## Compiler

`dotnet build -c Release`, avec le SDK .NET. Résultat : `bin/Release/Pixel-Duo.exe`.

## Licence

MIT. Pixel Duo est une version modifiée de [hop](https://github.com/Arjun-Ingole/hop), d'Arjun Ingole, qui n'est pas associé à ce projet. La police Instrument Sans est sous licence SIL Open Font License.
