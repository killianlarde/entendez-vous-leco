# Entendez-vous l'éco ? — l'archive complète

Neuf ans d'archives de l'émission d'économie de France Culture, rendues explorables :
**1 747 épisodes** du 28 août 2017 au 29 juin 2026, **2 228 invités**, **300 séries**,
**1 673 heures** d'écoute.

**→ [Explorer l'archive](https://killianlarde.github.io/entendez-vous-leco/)**

![Aperçu de l'explorateur](docs/capture-accueil.png)

## Pourquoi

Le site de Radio France présente l'émission en liste à défilement infini : pas de tri,
pas de filtre, pas de recherche dans les contenus. Impossible d'y répondre à des questions
simples comme « quels épisodes d'une heure sur l'inflation ? » ou « qu'a dit tel économiste
au fil de ses passages ? ».

Cette archive répond à ces questions. Elle est née d'un besoin personnel : retrouver les
**formats longs** (~1 h), qui étaient la norme de 2017 à 2024, avant la généralisation des
formats courts (~30 min) à partir de 2025. Le filtre « ≥ 45 min » est donc actif par défaut.

## Ce que fait l'explorateur

- **Recherche plein texte** sur les titres, les chapôs, les résumés complets, les noms de
  séries et les noms et qualités des invités.
- **Filtres combinables** : thème → sous-thème, croisement avec un second thème, série,
  invité, durée minimale réglable, plage d'années.
- **Index des invités** : 2 228 personnes, triables par nombre de passages, par ordre
  alphabétique ou par profession, chacune reliée à ses épisodes.
- **Vue séries** : les 300 semaines thématiques, avec leur période et leur thème dominant.
- **File d'écoute** : mise de côté d'épisodes, marquage « déjà écouté », export et import
  de la liste en JSON.
- Chaque épisode renvoie vers sa **page d'écoute officielle sur radiofrance.fr**.

L'archive s'adapte à l'écran : mise en page dense sur ordinateur, parcours repensé sur
téléphone — recherche en tête, filtres sur une ligne, fiche d'épisode plein écran.

## Comment elle a été fabriquée

1. **Extraction de la liste** (`scripts/extract_radiofrance.py`) — la page de l'émission est
   un site SvelteKit dont le défilement infini masque une pagination serveur `?p=N`.
   Piège notable : au-delà de la dernière page, le site ressert indéfiniment la même page au
   lieu de renvoyer une réponse vide ; la condition d'arrêt porte donc sur l'absence
   d'épisode *nouveau*, pas sur une page vide. Déduplication par URL, en gardant la
   diffusion originale plutôt que les rediffusions.
2. **Enrichissement** (`scripts/enrichir.py`) — visite des 1 747 pages d'épisode pour
   récupérer les résumés complets (médiane ~2 460 caractères, remplis à 100 %), les invités
   avec leur qualité telle qu'annoncée à l'antenne, et les références bibliographiques.
   Cache disque systématique, reprise possible après interruption.
3. **Classification thématique à deux niveaux** — 17 thèmes, ~65 sous-thèmes,
   multi-étiquettes. Scoring lexical par expressions régulières, pondéré (titre × 2, chapô
   × 1, résumé long plafonné à 3 pour qu'un texte long ne domine pas), puis harmonisation
   par série : une semaine thématique reçoit un thème cohérent, sauf divergence forte d'un
   épisode. Environ 8 % des épisodes gardent un signal lexical faible ; la recherche plein
   texte les rattrape.
4. **Génération** — les données sont servies en JSON (`data/`) à une interface React, et
   exportées en CSV (`donnees/`) et en classeur Excel.

Détail complet dans [`docs/`](docs/).

## Organisation du dépôt

| Chemin | Contenu |
|---|---|
| `index.html` | L'explorateur (interface et logique). |
| `data/` | Les données consommées par le site : épisodes, taxonomie, invités, séries. |
| `donnees/` | Les mêmes données en CSV, réutilisables : `base_finale.csv` (1 747 × 15), `invites_index.csv` (2 228 × 4). |
| `scripts/` | Les scripts d'extraction et d'enrichissement. |
| `docs/` | Contexte, dictionnaire des données, méthodologie. |
| `hors-ligne/` | Une version en fichier unique fonctionnant sans connexion, et le classeur Excel. |
| `assets/` | Polices, runtime, images. |

## Limites connues

- La classification est semi-automatique : ~136 épisodes ont un signal lexical faible et
  peuvent être mal rangés.
- Environ 40 épisodes de 2021 n'ont pas de bloc « Avec » sur le site source (gabarit
  différent cette année-là) : leurs invités manquent.
- 408 invités sur 2 228 ont une profession non déterminable depuis leur qualité affichée.
- La colonne `confiance` de `base_finale.csv` est vide dans cette version : l'indicateur
  était interne au pipeline et n'a pas été conservé dans les données publiées.

## Attribution

Projet personnel et indépendant, **sans lien avec Radio France ni France Culture**.

Les titres, résumés, descriptions et enregistrements de l'émission sont la propriété de
Radio France. Ils sont repris ici à des fins de documentation et d'orientation vers les
pages d'écoute officielles, vers lesquelles chaque épisode renvoie. **Retrait sur simple
demande.**

Le code de ce dépôt (scripts d'extraction, interface) est publié sous licence MIT.
