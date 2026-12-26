# UpdatED

Les mises à jour, d'un clic et en toute sécurité, des applications de depecheminds :
**BloadED**, **ZoomFloppED**, **GreasED**…

Ce dépôt est **public** et ne contient que les versions publiées (un zip par application) et de quoi les vérifier.
Le code source de chaque application reste dans son propre dépôt, privé.

## Télécharger

La dernière version de chaque application, prête à l'emploi : un clic dans **Releases** (colonne de droite), ou sur le zip ci-dessous, puis dézippez-le, c'est tout.
Ensuite, les nouvelles versions s'installent d'un clic depuis l'application elle-même.

<!-- telechargements -->
| Application | Version | Date | Télécharger | SHA-256 |
|---|---|---|---|---|
| **BloadED** | 0.13.1 | 2026-12-26 | [bloaded-0.13.1.zip](https://github.com/depecheminds/UpdatED/raw/main/bloaded/bloaded-0.13.1.zip) | `b33284de70fd3155…` |
| **GreasED** | 0.25.0 | 2026-12-26 | [greased-0.25.0.zip](https://github.com/depecheminds/UpdatED/raw/main/greased/greased-0.25.0.zip) | `68bb64bb9f7ac468…` |
| **ZoomFloppED** | 1.8.0 | 2026-12-26 | [zoomflopped-1.8.0.zip](https://github.com/depecheminds/UpdatED/raw/main/zoomflopped/zoomflopped-1.8.0.zip) | `b7fb20b4f1a328f6…` |
<!-- /telechargements -->

- **BloadED** : sous Windows, double-cliquez sur `BLOADED.bat` (Python s'installe tout seul la première fois) ; sous macOS et Linux, `./bloaded.sh`.

## BloadED en bref

Les transferts de disques Apple II, en français : un câble série entre un Apple II (II, II+, IIe, IIc, IIc+, IIGS) et un PC ou un Mac,
le PC fait le travail et l'iPhone ou l'iPad sert de télécommande.

- **Démarrer sans disquette** : sur l'Apple, `IN#2` (ou `IN£2` sur un clavier français) puis Retour. Le PC envoie BloadED par le câble, rien d'autre à taper.
- **Sur l'Apple, une touche par service**, menus en français ou en anglais, listes à choisir avec les flèches :
  **E** envoyer un disque au PC (Retour : la disquette suivante), **R** écrire une image sur un disque (disquette neuve formatée au passage),
  **W** copier un original protégé en `.woz`, **M** mettre à jour une sauvegarde de disque dur, **S** relire les blocs abîmés,
  **L** lancer un programme du PC, **T** tester la liaison, **A** régler la vitesse et l'alignement d'un lecteur 5,25".
- **Rapide** : une piste entière par tour de disquette, 115 200 bauds essayés tout seuls ; une copie coupée reprend où elle s'était arrêtée.
- **Sur le PC** : une page web pas à pas, l'aide à chaque écran, le diagnostic des pannes de câble ou de lecteur, « Ma collection » (recherche, doublons, disquettes à refaire), quatre looks (II+, IIe, IIc, IIGS).

## Comment ça marche, côté utilisateur

1. Au démarrage, l'application regarde ici s'il existe une version plus récente que la sienne.
2. Si oui, elle l'annonce (« BloadED 0.9.0 est disponible ») avec ce qui change.
3. Un clic : elle télécharge, **vérifie**, remplace ses fichiers et redémarre. Les réglages et les données de l'utilisateur ne sont pas touchés.
   L'ancienne version est gardée dans le dossier caché `.ancienne-version` de l'application.

## Pourquoi c'est sûr

| Menace | Protection |
|---|---|
| Quelqu'un s'intercale sur le réseau (« man in the middle », Wi-Fi public) | Tout passe en **HTTPS**, certificat vérifié ; une adresse `http://` ou une redirection hors HTTPS est refusée. |
| Le dépôt ou le zip est modifié par un tiers | Chaque manifeste est **signé en Ed25519** avec une clé secrète qui ne quitte jamais l'ordinateur de l'éditeur. L'application ne connaît que la clé publique (`cles/updated.pub`) : un manifeste dont la signature ne correspond pas est refusé. |
| Un zip remplacé par un autre | Le manifeste signé donne la **taille** et l'empreinte **SHA-256** exactes du zip : la moindre différence et rien n'est installé. |
| Une vieille version (avec une faille) présentée comme neuve | Refusée : seule une version **plus récente** que celle installée est acceptée. |
| La version d'une autre application | Refusée : le manifeste signé porte le **nom de l'application**. |
| Un zip piégé (`../`, chemins absolus, liens) | Refusé avant toute écriture ; le zip est déballé à part, puis les fichiers sont remplacés. |

## Organisation

```
cles/updated.pub          clé publique (à copier dans chaque application)
updated.py                le module, un seul fichier sans dépendance (Python 3.9+)
outils/publier.py         publier une version (signe le manifeste)
outils/nouvelle_cle.py    créer la paire de clés (fait une fois pour toutes)
tests/test_updated.py     tests (signature, fichiers modifiés, chemins dangereux…)
bloaded/                  manifeste.json, manifeste.sig, bloaded-x.y.z.zip
zoomflopped/              (pas encore de version)
greased/                  (pas encore de version)
```

## Brancher une application (ZoomFloppED, GreasED…)

1. Copier `updated.py` dans l'application et y mettre la clé publique de `cles/updated.pub`.
2. Au démarrage : `UpdatED("zoomflopped", __version__, CLE, dossier_de_l_appli).verifier()` ;
   si une version est rendue, la proposer, puis `installer(info)` et redémarrer l'application.
3. Le zip publié contient un dossier de tête (`zoomflopped/…`) avec tous les fichiers de l'application.
   Les dossiers `python/`, `.ancienne-version/` et `.maj` ne sont jamais remplacés.

Une application en Python l'utilise telle quelle. Pour une application écrite dans un autre langage, le principe est le même :
lire `<appli>/manifeste.json`, vérifier `manifeste.sig` (Ed25519, en hexadécimal, sur les octets exacts du manifeste) avec la clé publique, puis le SHA-256 du zip.

## Publier une version

```
python3 outils/publier.py bloaded 0.8.0 bloaded-0.8.0.zip --cle /chemin/updated.cle \
    --notes-fr "Ce qui change" --notes-en "What's new"
git add bloaded && git commit -m "BloadED 0.8.0" && git push
```

La clé secrète (`updated.cle`) n'est **jamais** dans ce dépôt ni dans aucun autre.
