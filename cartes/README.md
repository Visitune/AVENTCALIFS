# Carte et vidéo de vœux 2027

Cette carte et cette vidéo de vœux 2027 présentent l’offre VisiPilot : **IA & automatisation sur le terrain**, au service de la performance et de la sécurité des aliments.

| Fichier | Format | Usage |
|---|---|---|
| `carte-bonne-annee-2027.png` | 1080 × 1350 px (4:5) | Carte image : e-mail, WhatsApp, réseaux sociaux, impression |
| `video-bonne-annee-2027.mp4` | 1080 × 1920 px (9:16), 12 s, 30 fps, sans audio | Vidéo de carte pour stories, WhatsApp, téléphone |
| `index.html` | page de présentation | Affiche la carte et la vidéo, avec liens de téléchargement |

Les deux supports sont bilingue français/anglais et reprennent la charte VisiPilot (bannière de Noël, logo transparent, palette rouge/or/bleu marine). Le texte reprend les messages du site : « L’efficacité se construit sur le terrain, pas dans les slides », avec l’IA & l’automatisation pour la performance et la sécurité des aliments. Aucune mention du calendrier de l’Avent n’est incluse.

## Régénérer

Prérequis : Python 3 avec `Pillow` et `imageio-ffmpeg`.

```bash
python3 -m pip install --user pillow imageio-ffmpeg
python3 admin/make_carte_video.py
```

Options :

```bash
python3 admin/make_carte_video.py --seconds 15   # vidéo plus longue
python3 admin/make_carte_video.py --preview      # vidéo de test courte (3 s)
```

Le script lit :

- `cartes/assets/banner-noel.png` (bannière de Noël du dépôt) ;
- `cartes/assets/logo-visipilot-noel-transparent.png` ;
- les polices dans `cartes/fonts/` (Playfair Display et Roboto, polices libre droits).

Il écrit :

- `cartes/carte-bonne-annee-2027.png` ;
- `cartes/video-bonne-annee-2027.mp4`.

## Remarques

- La vidéo est verticale (9:16), adaptée aux téléphones et aux stories. Une version paysage peut être ajoutée si nécessaire.
- Aucune musique n'est incluse ; la vidéo fonctionne donc sans audio.
- Les fichiers sont statiques : ils peuvent être hébergés tels quels sur Netlify, GitHub Pages ou un espace de stockage.