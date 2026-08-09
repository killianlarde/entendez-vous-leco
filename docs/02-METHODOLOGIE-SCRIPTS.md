# Méthodologie & scripts — comment tout a été fabriqué, comment le maintenir

Pour un assistant qui doit corriger, régénérer ou étendre les données. Python 3.10+,
dépendances : `requests`, `beautifulsoup4` (et `openpyxl` pour l'Excel).

## 1. Architecture du site source (radiofrance.fr, constatée en août 2026)

- Site **SvelteKit** (pas de `__NEXT_DATA__` ; payload d'hydratation `__sveltekit_*`).
  La route `/__data.json` existe mais **redirige/déçoit** sur ces pages — on parse le HTML.
- Le défilement infini masque une **pagination serveur classique `?p=N`** (~17 épisodes
  par page). Piège : au-delà de la dernière page, le site **ressert indéfiniment la même
  page** au lieu de renvoyer vide → condition d'arrêt = « 2 pages consécutives sans
  épisode *nouveau* », pas « page vide ».
- Chaque épisode est une carte :
  ```html
  <div class="CardSide" type="episode" duration="3552" startdate="1710223200">
    <p class="title"><a href="/franceculture/podcasts/...">TITRE</a></p>
    <p class="subtext">CHAPÔ</p>
  ```
  Attributs précieux : `type` (`episode` vs `redistribution` — permet d'écarter les
  rediffusions/BEST OF au profit de l'originale), `duration` (secondes),
  `startdate` (timestamp Unix). Les cartes `type` absent = séries/personnes, à ignorer.
- **Pages épisode** (passe 2) : mêmes cartes `CardSide` pour les invités, sous un
  `<h2>Avec</h2>` (`p.title` = nom, `p.subtext` = qualité) ; résumé long dans les
  `<p class="…typo-paragraph…">` de ≥ 80 caractères ; références dans les `<ul>` suivant
  les `<h2>` contenant « Référence ».
- **Encodage** : forcer `r.encoding = "utf-8"` sur les réponses `requests`, sinon
  mojibake (« marchÃ© »). Une fonction `repare_encodage()` répare les caches déjà pollués.
- Politesse : User-Agent navigateur, `time.sleep(1.2)` entre requêtes, cache disque
  systématique (HTML bruts conservés → reprise sans re-scraper, reparse hors ligne).

## 2. Pipeline (ordre d'exécution)

1. `extract_radiofrance.py` → `episodes.csv` (+ `series.csv`). Parcourt `?p=1..N`,
   parse les cartes, déduplique par URL en gardant la diffusion originale et la date la
   plus ancienne.
2. Classification (voir §3) → `classification_v1.csv` (mêmes lignes + `theme`,
   `sous_theme`, `themes_secondaires`, `confiance`).
3. `enrichir.py` (lit `classification_v1.csv`) → `episodes_enrichis.csv` : visite chaque
   page épisode, ajoute `resume_long`, `invites`, `references`. ~45-60 min, interruptible
   (cache `cache_episodes/`), relançable pour les échecs.
4. Re-scoring avec les résumés longs + index invités → **`base_finale.csv`** et
   **`invites_index.csv`**.
5. Génération des livrables : page HTML (données JSON injectées dans un template) et
   classeur Excel (openpyxl, 4 feuilles, tableaux + liens hypertexte, sans formules).

## 3. Classification thématique (semi-automatique)

- **Scoring lexical** : pour chaque couple (thème, sous-thème), une expression régulière
  de mots-clés (sur texte minusculisé et désaccentué). Score épisode =
  2 × occurrences dans le titre + 1 × dans le chapô + occurrences dans le résumé long
  **plafonnées à 3** (pour qu'un long texte ne domine pas). Thème principal = meilleur
  score total ; sous-thème = meilleur sous-score du thème retenu ; secondaires = thèmes
  de score ≥ 3 (max 3). `(général)` quand le thème gagne sans sous-thème précis.
- **Harmonisation par série** : clé de série extraite du titre (préfixe avant `n/m`,
  ou avant `·`, cas spécial « L'économie selon… »). Pour les séries ≥ 2 épisodes, le
  thème agrégé de la série s'impose à ses membres **sauf divergence forte** (score propre
  de l'épisode dépassant de ≥ 5 le score du thème de série) — principe validé par
  Killian : « séries cohérentes si possible, pas obligatoires ».
- **5 corrections manuelles** (épisodes sans aucun signal lexical), codées en dur dans un
  dict `OVERRIDES` (attention aux espaces insécables `\xa0` dans les titres — normaliser
  avant comparaison).
- **Confiance** : `haute` (score ≥ 6), `moyenne` (≥ 3), `basse` (< 3), `manuelle`.
  Répartition finale : 1233 / 373 / 136 / 5. Les erreurs résiduelles se concentrent dans
  les 136 « basse ».
- Historique utile : la v1 (sans résumés longs) comptait 418 « basse » ; l'intégration
  des résumés longs a changé le thème principal de 482 épisodes et divisé l'incertitude
  par trois. **Toute correction future doit donc re-scorer sur titre + chapô + résumé
  long**, jamais sur le titre seul.

## 4. Corriger une classification (demande probable de Killian)

Killian signalera des épisodes mal rangés à l'usage. Deux voies :

- **Ponctuel** : ajouter l'épisode au dict `OVERRIDES` (titre exact → (thème,
  sous-thème)) et régénérer `base_finale.csv` puis les livrables.
- **Systématique** (même erreur répétée) : ajuster la regex du sous-thème concerné,
  re-scorer, et **contrôler la diff** (nombre d'épisodes qui changent de thème) avant de
  livrer.

Fusion des petits sous-thèmes (< 8 en principal : Cryptomonnaies, Care, Management…) :
envisagée, non faite — décision à prendre avec Killian.

## 5. Mettre à jour avec les nouveaux épisodes

L'émission continue de publier. Procédure :
1. Relancer `extract_radiofrance.py` **après avoir vidé uniquement `cache/page_001.html`
   à `page_00N.html` des premières pages** (les nouvelles diffusions apparaissent en tête
   de pagination ; le reste du cache est réutilisable). Plus simple et sûr : supprimer
   tout `cache/` — ~4 min de re-téléchargement.
2. Rejouer la classification, puis `enrichir.py` (seuls les épisodes absents de
   `cache_episodes/` seront téléchargés).
3. Régénérer `base_finale.csv`, l'index invités et les livrables.
Les caches font que seule la nouveauté coûte du réseau.

## 6. Pièges rencontrés (à ne pas redécouvrir)

- Boucle infinie si la condition d'arrêt attend une page vide (cf. §1).
- Mojibake UTF-8/latin-1 si `r.encoding` n'est pas forcé.
- Espaces insécables (`\xa0`) dans certains titres → normaliser avant toute comparaison
  de chaînes.
- Titres dupliqués entre original et « [BEST OF] » → toujours dédupliquer par **URL**.
- ~40 pages épisode de 2021 sans bloc « Avec » (gabarit différent) : normal, pas un bug.
- Excel : pas de formules dans les livrables (données statiques) ; liens hypertexte posés
  cellule par cellule (`cell.hyperlink`), police Arial.
