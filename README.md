# AVENTCALIFS — Calendrier de l'Avent 2026 → Vœux 2027

> 🎄 **Calendrier en ligne : <https://visitune.github.io/AVENTCALIFS/>** (remplacez cette URL par l'URL Netlify après déploiement).
> Édition précédente (2026) : [`legacy/index.html`](legacy/index.html) · ancien calendrier quiz : [`legacy/calendrier-quiz-2024.html`](legacy/calendrier-quiz-2024.html)
> Logo de Noël réutilisable en signature : [`logo-visipilot-noel.png`](logo-visipilot-noel.png) — snippet prêt à l'emploi : [`signature.html`](signature.html).

Application statique (aucun build, aucun backend) pour le dépôt `Visitune/AVENTCALIFS`, déployée sur Netlify (team `m00n69`).

## Comportement

| Période | Affichage |
|---|---|
| 1er–31 décembre 2026 | Calendrier interactif : cases 1–24 déverrouillées jour par jour, case 25 « Vœux » verrouillée |
| À partir du 1er janvier 2027 | Carte **Bonne Année 2027 / Happy New Year 2027**, bilingue FR/EN |
| Hors période | Carte de vœux (avec lien « Revoir le calendrier ») |

Aperçu sans attendre la date :
- `index.html?demo=1` → toutes les cases ouvertes (idéal pour voir toutes les fiches d'outils) ;
- `index.html?demo=wishes` → directement la carte de vœux ;
- `index.html?date=2026-12-24` → **simule un jour précis** : cases 1→23 « passées », case 24 active, case 25 verrouillée ;
- `index.html?date=2027-01-01` → simule le 1er janvier 2027 : bascule vers les vœux.

Ces paramètres peuvent être combinés : `?date=2026-12-10&demo=1` ouvre toutes les fiches tout en gardant la date choisie pour le fond d'écran.

### Fond d'écran

Le fond est choisi par **jour du mois**, pas au hasard : `index = jour % 7` sur les 7 photos de `asset/`. Il change donc chaque jour calendaire et repasse sur la première image tous les 7 jours. Le changement est appliqué **au chargement de la page** : une page laissée ouverte pendant la nuit garde son fond jusqu'au rechargement (F5).

## Arborescence

```
.
├── index.html                 # page unique : avent 2026 + vœux 2027
├── catalogue.html             # vitrine filtrable de 71 applications
├── cartes/                    # carte PNG 2027, vidéo MP4, page de présentation
├── tools.json                 # SOURCE de vérité : 24 outils du calendrier
├── tools.js                   # copie de tools.json (fallback file://)
├── catalogue.json             # 71 applications du catalogue
├── catalogue.js               # copie de catalogue.json (fallback file://)
├── asset/
│   ├── noel/noel-01…06.png    # 6 bannières de Noël utilisées dans l'app
│   └── previews/              # 24 captures d'outils
├── VisiPilot_6_versions_Noel_individuelles/  # visuels d'origine (conservés)
├── netlify.toml               # publish = "."
├── logo.png                   # logo VisiPilot fourni (source)
├── logo-visipilot-noel.png    # logo signature (fond blanc, 300×81)
├── logo-visipilot-noel-transparent.png
├── signature.html             # snippets e-mail prêts à copier
├── legacy/
│   ├── index.html             # ancienne page de vœux 2026
│   └── calendrier-quiz-2024.html
├── admin/
│   ├── tools-editor.html      # éditeur / validateur / téléchargement des JSON
│   ├── generate-data.py       # régénération depuis « Parc applications.html »
│   ├── make_logo.py           # régénération du logo de Noël
│   └── make_carte_video.py    # génère la carte et la vidéo de vœux 2027
└── archive/
    ├── index_old.html         # ancien calendrier quiz (historique)
    └── …                      # banques de questions IFS (historique)
```

**Important** : ce dossier est destiné à être **copié à la racine du dépôt existant**, en conservant le dossier `asset/` du repo (les images sont référencées en `raw.githubusercontent.com`, aucun téléchargement local n'est nécessaire).

## Données

`tools.json` contient exactement 24 objets :

```json
{
  "day": 1,
  "title": "Visi-orob",
  "repo": "M00N69/Visi-orob",
  "demo": "https://m00n69.github.io/Visi-orob/",
  "host": "GitHub Pages",
  "category": "Données & outils",
  "summary_fr": "…",
  "summary_en": "…",
  "highlight": "…",
  "tags": ["eau", "données"]
}
```

- Les titres, résumés et URLs proviennent du fichier **`C:\Users\mmahj\OneDrive\Bureau\Parc applications.html`** (`DATA.apps`, généré le 22/11/2026). Aucun contenu n'a été inventé.
- `repo` vaut `null` pour les 12 outils sans dépôt GitHub public (clés `nl:` dans le fichier source) : leur fiche n'affiche alors que le bouton « Ouvrir l'outil ».
- `fsc3d.netlify.app` est marqué `inactif` dans le fichier source mais répond HTTP 200 ; il est intégré à la demande de l'utilisateur.
- Les doublons sont dédupliqués par nom : par exemple seul `Visitune/rappelconso` (déploiement actif) est retenu.
- Le jour 5 est **Food Risk Intelligence** (`visitune.github.io/foodriskintel/`) : il remplace l'ancien RASFF Analytics hébergé sur Vercel.

### Aperçus dans les fenêtres d'outils

Chaque fenêtre affiche **uniquement** l'outil : son aperçu (capture de sa première page), sa description FR/EN, son point fort, ses étiquettes et un bouton « Ouvrir l'outil ». Le lien « Voir le code » a été supprimé.

Les captures sont dans `asset/previews/preview-01.jpg` … `preview-24.jpg`. Elles sont affichées dans un cadre de navigateur factice ; si une image manque ou ne charge pas, un aperçu de repli s'affiche automatiquement. Ces captures ont été prises le 02/12/2026 : certains outils peuvent avoir évolué depuis.

### Design festif

Guirlande de lumières clignotantes, sapin animé, flocons à trois profondeurs avec déviation, étoiles scintillantes, numéros dégradés or/givre, case du jour pulsante, confettis lors de l'ouverture des vœux, titre à effet shimmer. Toutes les animations sont désactivées automatiquement si le système demande « réduire les animations ».

### Du 25 au 31 décembre

Le calendrier contient les jours 1 à 24 plus la case 25 « Vœux ». La case 25 reste verrouillée jusqu'au 1er janvier 2027. Du 25 au 31 décembre, les cases 1-24 sont donc marquées « passées » et le compteur affiche 24/25 : il n'y a pas de contenu nouveau à publier pour ces dates. Le 1er janvier, le site bascule automatiquement sur la carte Bonne Année 2027 (bilingue FR/EN).

La bascule est gérée côté client, selon la date/heure du visiteur : il n'y a pas de tâche planifiée ni de déploiement à faire le 29 ou le 31 décembre. Pour vérifier la bascule sans attendre, utiliser `index.html?date=2027-01-01`.

### Cartes et vidéos de vœux

Deux supports sont prêts dans le dossier `cartes/` :

- [`cartes/carte-bonne-annee-2027.png`](cartes/carte-bonne-annee-2027.png) — carte image 1080 × 1350 px, bilingue FR/EN, sur l’IA & l’automatisation sur le terrain (performance & food safety) ;
- [`cartes/video-bonne-annee-2027.mp4`](cartes/video-bonne-annee-2027.mp4) — vidéo 1080 × 1920 px, 12 s, 30 fps, sans audio, même message ;
- [`cartes/index.html`](cartes/index.html) — page de présentation avec les deux fichiers et les liens de téléchargement.

Les fichiers peuvent être régénérés avec :

```bash
python3 admin/make_carte_video.py
```

Voir [`cartes/README.md`](cartes/README.md) pour les détails et les options.

### Les 6 bannières de Noël

Les six visuels fournis dans `VisiPilot_6_versions_Noel_individuelles/` ont été copiés dans `asset/noel/noel-01.png … noel-06.png` (noms simplifiés pour les URL). Ils sont utilisés à quatre endroits :

| Emplacement | Bannière affichée |
|---|---|
| Bandeau du calendrier | `noel-01 … 06` selon le **jour courant** (`jour % 6`) |
| Pied de page | idem, synchronisé avec le bandeau |
| Fenêtre d'un outil | bannière du **jour de l'outil** (`jour % 6`) : elle change donc d'un outil à l'autre |
| Carte de vœux 2027 | `noel-06` (Lanterne) |
| Catalogue | bannière du **jour courant** (`?date=` fonctionne aussi) |

Ainsi, en naviguant du 1er au 6 décembre, l'ensemble de l'interface change de visuel chaque jour, puis la rotation recommence. Le dossier d'origine est conservé tel quel dans le projet.

### Modifier la liste

1. Ouvrir `admin/tools-editor.html` dans un navigateur ;
2. modifier le JSON, cliquer **Valider**, puis télécharger **tools.json** ET **tools.js** ;
3. remplacer les deux fichiers à la racine.

Ou régénérer l'ensemble (calendrier **et** catalogue) depuis la source :

```powershell
python admin/generate-data.py "C:\Users\mmahj\OneDrive\Bureau\Parc applications.html"
```

Le catalogue contient les 71 applications actives, non personnelles et non internes du fichier source.

## Déploiement

### 1. Pousser sur GitHub

Depuis le dossier copié dans le dépôt :

```powershell
git add index.html catalogue.html tools.json tools.js catalogue.json catalogue.js netlify.toml README.md signature.html logo.png logo-visipilot-noel*.png asset/noel asset/previews VisiPilot_6_versions_Noel_individuelles admin legacy archive cartes
git commit -m "Carte et vidéo de vœux 2027 : IA & automatisation sur le terrain"
git push origin main
```

(`archive/` contient les anciens fichiers : vous pouvez les supprimer de la racine du repo s'ils y sont encore.)

### 2. Netlify

1. <https://app.netlify.com/teams/m00n69/projects> → **Add new site → Import an existing project**.
2. Choisir le dépôt GitHub `Visitune/AVENTCALIFS`, branche `main`.
3. Netlify détecte `netlify.toml` : **Build command vide**, **Publish directory = `.`**.
4. Déployer. Site accessible sur `*.netlify.app` ; un domaine personnalisé peut être ajouté dans **Site configuration → Domain management**.

Aucune variable d'environnement n'est nécessaire.

## Vérifications effectuées

- `tools.json` : 24 entrées, jours 1–24 uniques, URLs https valides ;
- `catalogue.json` : 71 entrées, déplois actifs (probe HTTP 200) ;
- ouverture des pages en `file://` (fallback `tools.js` / `catalogue.js`) et en `http://` (fetch des JSON) ;
- modes `?demo=1` et `?demo=wishes`.
