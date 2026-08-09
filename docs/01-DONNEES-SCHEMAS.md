# Données du projet — dictionnaire et taxonomie

Référence exacte des fichiers de données. Le fichier maître est **`base_finale.csv`**
(UTF-8 avec BOM, séparateur virgule, guillemets standard CSV).

## 1. `base_finale.csv` — 1747 lignes × 15 colonnes

| Colonne | Contenu | Exemple / format |
|---|---|---|
| `date` | Date de diffusion originale | `2024-03-12` (ISO, triable) |
| `titre` | Titre complet, incluant l'éventuelle numérotation de série | `Propriété intellectuelle 1/4 · La guerre des brevets` |
| `resume` | Chapô court (texte affiché dans la liste du site) | ~150 caractères |
| `serie` | Nom de la série (semaine thématique) extrait du titre ; vide si épisode isolé | `Le mot de l'éco` |
| `duree` | Durée lisible | `59:12` ou `1:02:07` |
| `duree_sec` | Durée en secondes (entier) — **clé du filtre formats longs : ≥ 2700 s = ≥ 45 min** | `3552` |
| `type` | `episode` (diffusion originale) — les rediffusions ont été dédupliquées au profit de l'originale | |
| `url` | Lien absolu vers la page d'écoute officielle | `https://www.radiofrance.fr/franceculture/podcasts/...` |
| `theme` | Thème principal (1 parmi 17, voir §3) | |
| `sous_theme` | Sous-thème principal au sein du thème ; `(général)` si aucun sous-thème précis | |
| `themes_secondaires` | 0 à 3 thèmes secondaires, séparés par ` \| ` | `Monnaie & finance \| Chine` |
| `confiance` | Qualité de la classification : `haute` (1233), `moyenne` (373), `basse` (136), `manuelle` (5) | usage interne, ne pas afficher |
| `resume_long` | Résumé complet en paragraphes (séparés par `\n\n`), plafonné à 4000 car. Médiane ~2460 car. Rempli à 100 %. | |
| `invites` | Invités au format `Nom (qualité) \| Nom (qualité)…` — 1681/1747 remplis | `Benjamin Bürbaumer (Économiste et auteur de…) \| Emmanuel Véron (Géographe…)` |
| `references` | Références sonores/bibliographiques, séparées par ` \| `, plafonnées à 2000 car. — 1174/1747 remplis | |

## 2. `invites_index.csv` — 2228 lignes × 4 colonnes

| Colonne | Contenu |
|---|---|
| `nom` | Nom de l'invité (déduplication par chaîne exacte — de rares doublons orthographiques peuvent subsister) |
| `profession` | 1 des 16 catégories, déduite par mots-clés de la qualité : Économiste (420), Chercheur·se autre (483), Sociologue (255), Historien·ne (149), Journaliste (89), Dirigeant·e/entrepreneur·e (86), Géographe (75), Philosophe (65), Politiste (61), Juriste/avocat·e (60), Écrivain·e (24), Anthropologue (19), Haut fonctionnaire (13), Responsable politique (9), Syndicaliste (8), Démographe (4) — et « Autre / non précisé » (408) |
| `qualite` | Présentation la plus fréquente à l'antenne (texte brut) |
| `nb_episodes` | Nombre de passages. 81 invités récurrents (≥ 5). Top : Sébastien Jean (16), Nadine Levratto (15), Jean-Marc Daniel (15), Sylvie Matelly (13), J. Couppey-Soubeyran, H. Périvier, A.-L. Delatte (12) |

## 3. Taxonomie — 17 thèmes, sous-thèmes et volumes (attribution principale)

Les volumes sont ceux du thème **principal** ; un épisode peut aussi apparaître en
secondaire ailleurs. Total = 1747.

1. **Géopolitique & puissances** (259) : Europe & UE (83) · Guerre, défense & sanctions (69) · États-Unis (58) · Chine (45) · (général) (4)
2. **État, impôts & dette publique** (219) : Politiques économiques françaises (102) · Services publics & régulation (55) · Fiscalité & impôts (40) · Dette & budget publics (17) · (général) (5)
3. **Économistes & pensée économique** (186) : Portraits d'économistes (85) · Économie & philosophie/morale (43) · La discipline — méthodes, enseignement, vocabulaire (31) · Grands courants & théories (21) · (général) (6)
4. **L'économie selon… la culture** (165) : Autres figures (68) · Écrivains & littérature (37) · Musique, arts & scène (31) · Cinéma & séries (25) · (général) (4) — *série d'été emblématique : l'économie vue par des artistes*
5. **Environnement, énergie & agriculture** (139) : Climat & transition (48) · Ressources & matières premières (34) · Énergie (31) · Agriculture & pêche (23) · (général) (3)
6. **Consommation & vie quotidienne** (132) : Tourisme & loisirs (26) · Marchés singuliers & illicites (25) · Culture, médias & industries créatives (21) · Alimentation & cuisine (21) · Sport (16) · Luxe, mode & publicité (11) · (général) (8) · Lieux & objets de l'économie (4)
7. **Travail & emploi** (107) : Conditions & sens du travail (59) · Chômage & marché du travail (20) · Syndicats & conflits sociaux (11) · Salaires & temps de travail (8) · Retraites (7) · (général) (2)
8. **Monnaie & finance** (96) : Banques, crises financières & spéculation (42) · Banques centrales, euro & monnaie (32) · Inflation & prix (19) · Cryptomonnaies (3)
9. **Entreprises & industrie** (88) : Industrie & désindustrialisation (45) · Actionnaires, gouvernance & profits (14) · Patrons & histoires d'entreprises (13) · Start-ups & entrepreneuriat (9) · Management & organisation (4) · (général) (3)
10. **Logement, santé & éducation** (86) : Santé & médicament (47) · Logement & immobilier (23) · École & université (16)
11. **Inégalités & protection sociale** (65) : Classes sociales & mobilité (25) · Riches, patrimoine & héritage (19) · Pauvreté & minima sociaux (13) · État-providence & Sécurité sociale (6) · (général) (2)
12. **Développement, Suds & migrations** (53) : Asie & émergents (19) · Colonisation & esclavage (13) · Migrations (8) · Afrique (7) · Aide, ONG & philanthropie (6)
13. **Numérique & technologies** (50) : Numérique & innovation — général (24) · Plateformes & GAFA (12) · IA, robots & automatisation (8) · Données & surveillance (5) · (général) (1)
14. **Capitalisme & alternatives** (37) : Histoire & mutations du capitalisme (15) · Marx & critiques radicales (10) · Socialismes & planification (7) · Décroissance, communs & coopératives (5)
15. **Genre & économie** (35) : Femmes & travail (20) · Famille & natalité (13) · Care & travail domestique (2)
16. **Mondialisation & commerce** (17) : Chaînes de valeur & délocalisations (9) · Libre-échange & protectionnisme (8)
17. **Croissance, crises & conjoncture** (13) : Crises & récessions (7) · Croissance, PIB & productivité (5) · (général) (1)

## 4. Repères statistiques utiles

- **Période** : 2017-08-28 → 2026-06-29. Volumes annuels : 2017 : 71 · 2018 : 206 ·
  2019 : 210 · 2020 : 189 · 2021 : 197 · 2022 : 222 · 2023 : 195 · 2024 : 214 ·
  2025 : 170 · 2026 : 73.
- **Bascule de format** (le fait central pour Killian) : durée médiane **59 min chaque
  année de 2017 à 2024**, puis apparition de formats courts en 2025 et **médiane 31 min
  en 2026**. ~1660 épisodes ≥ 45 min.
- **Séries** : ~300 séries de ≥ 2 épisodes (semaines thématiques de 3-5 épisodes,
  numérotées `n/m` dans les titres). Les plus grosses : « Le mot de l'éco » (40),
  « Les lieux de l'éco » (39), « L'économie selon… » (regroupement).
- **~1650 heures** d'écoute au total.
