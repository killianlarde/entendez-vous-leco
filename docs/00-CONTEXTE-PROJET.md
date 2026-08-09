# Projet « Archive Entendez-vous l'éco ? » — document de transmission

> **À lire en premier.** Ce document donne tout le contexte à un assistant (Claude ou autre)
> qui reprend le projet sans aucun historique. Documents associés :
> `01-DONNEES-SCHEMAS.md` (dictionnaire des données), `02-METHODOLOGIE-SCRIPTS.md`
> (comment tout a été fabriqué, comment mettre à jour), `03-BRIEF-CLAUDE-DESIGN.md`
> (brief spécifique pour la refonte visuelle).

## 1. Le commanditaire et sa demande

**Killian** veut explorer confortablement l'archive complète de l'émission d'économie
**« Entendez-vous l'éco ? » (France Culture)** — environ neuf ans d'émission — pour choisir
quoi écouter selon ses goûts. Le site de Radio France ne le permet pas : liste à défilement
infini, aucun tri, aucun filtre.

Points importants sur ses attentes, établis au fil du projet :

- **Le critère n° 1 est la durée.** Killian aime les formats longs (~1 h) qui étaient la
  norme de 2017 à 2024 ; il n'aime pas du tout les formats courts (~30 min) généralisés
  après le départ de la productrice historique Tiphaine de Rocquigny (été 2024). Le projet
  a d'ailleurs commencé comme « recenser les épisodes de Rocquigny » avant qu'il précise
  que le présentateur lui est indifférent : c'est le format long qui compte.
- **Il veut un outil de tri avancé, un « beau produit fini »** : filtres par thème
  (premier filtre déjà précis, second filtre encore plus précis — il a explicitement
  refusé des « grandes familles » abstraites au niveau 1), par invité, par série, par
  durée, par année ; recherche plein texte ; chaque épisode relié à sa page d'écoute
  officielle sur radiofrance.fr.
- Il a refusé un marquage « actualité vs intemporel ».
- Il tient à l'**index des invités** : recherchable, triable par alphabet, nombre de
  passages, profession/spécialité.
- Méthode de travail appréciée : **discuter et valider avant de produire**, échantillons
  de contrôle, honnêteté sur les limites. Pour tout ce qui est technique à exécuter chez
  lui : instructions **pas à pas, très pédagogiques** (il utilise PyCharm ; d'habitude sur
  MacBook, parfois sur un PC Windows — fournir des instructions valables pour les deux).

## 2. Ce qui a été réalisé (état au 9 août 2026 — projet v1 livré)

1. **Extraction de la liste complète** des épisodes depuis la page de l'émission
   (`https://www.radiofrance.fr/franceculture/podcasts/entendez-vous-l-eco`, pagination
   `?p=N`) : **1747 épisodes uniques**, du 28 août 2017 (lancement) au 29 juin 2026,
   avec date, titre, chapô, durée (secondes), type (original/rediffusion), URL.
2. **Seconde passe** sur chacune des 1747 pages d'épisode pour récupérer le **résumé long**
   (paragraphes d'article, médiane ~2460 caractères), les **invités avec leur qualité**
   (« Économiste et auteur de… ») et les **références** sonores/bibliographiques.
3. **Classification thématique à deux niveaux** : 17 thèmes précis, ~65 sous-thèmes,
   multi-étiquettes (1 thème principal + jusqu'à 3 secondaires). Méthode semi-automatique
   (scoring lexical + harmonisation par série + corrections manuelles) — détail dans
   `02-METHODOLOGIE-SCRIPTS.md`. Taxonomie **validée par Killian**.
4. **Index des invités** : 3498 mentions, **2228 personnes uniques**, profession déduite
   de la qualité affichée à l'antenne (16 catégories), nombre de passages.
5. **Deux livrables v1** :
   - `archive-entendez-vous-leco.html` (~7 Mo) : page **autonome hors ligne** (données
     embarquées en JSON), 3 onglets (Épisodes / Index des invités / Séries), recherche
     plein texte, filtres combinables, cartes dépliables, liens « Écouter sur Radio
     France ». C'est cette page que **Claude Design doit refondre en mieux**.
   - `archive-entendez-vous-leco.xlsx` : 4 feuilles (Lisez-moi, Épisodes, Invités,
     Séries), tableaux filtrables, titres cliquables.

## 3. Fichiers du projet (chez Killian, dossier `RADIO FRANCE`)

| Fichier | Rôle |
|---|---|
| `base_finale.csv` | **LA base de référence** : 1747 lignes × 15 colonnes (tout : dates, titres, résumés longs, invités, thèmes…). Toute suite du projet part de ce fichier. |
| `invites_index.csv` | Index des 2228 invités (nom, profession, qualité, nb d'épisodes). |
| `archive-entendez-vous-leco.html` | Livrable v1 — référence fonctionnelle pour la refonte. |
| `archive-entendez-vous-leco.xlsx` | Livrable v1 Excel. |
| `extract_radiofrance.py` | Script d'extraction de la liste (passe 1). |
| `enrichir.py` | Script de la passe 2 (pages épisodes → résumés longs, invités, références). |
| `episodes.csv`, `series.csv`, `classification_v1.csv`, `episodes_enrichis.csv` | Étapes intermédiaires, conservées pour traçabilité. |
| dossiers `cache/` et `cache_episodes/` | HTML bruts téléchargés (reparsables hors ligne, permettent de reprendre sans re-scraper). |

## 4. Limites connues et pistes de suite

- **Classification** : 136 épisodes sur 1747 en confiance « basse » (signal lexical faible)
  peuvent être mal rangés ; la recherche plein texte les rattrape. Correction possible sur
  exemples signalés par Killian.
- **Sous-thèmes déséquilibrés** : quelques sous-thèmes ont < 8 épisodes en attribution
  principale (Cryptomonnaies, Care…) — fusion envisageable, non faite pour préserver la
  précision des filtres. Un sous-thème « (général) » sert de repli quand aucun sous-thème
  précis ne matche.
- **Invités** : ~40 épisodes de 2021 sans bloc invités (mise en page différente cette
  année-là) ; 408 invités « profession non précisée » (qualité absente ou vague).
- **Références** tronquées à 800 caractères dans le HTML (complètes dans les CSV).
- **Mise à jour** : l'émission continue ; le pipeline permet d'ajouter les nouveaux
  épisodes (voir `02-METHODOLOGIE-SCRIPTS.md`, section « Mettre à jour »).
- **Refonte visuelle** du HTML → confiée à Claude Design (`03-BRIEF-CLAUDE-DESIGN.md`).
