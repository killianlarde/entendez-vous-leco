# Brief pour Claude Design — refonte de l'explorateur d'archive

## La mission en deux phrases

Concevoir une **version nettement plus aboutie visuellement** d'un explorateur d'archive
radiophonique : les **1747 épisodes** de « Entendez-vous l'éco ? » (France Culture,
2017-2026), avec leurs résumés complets, 2228 invités et 300 séries thématiques. Une
version 1 fonctionnelle existe (`archive-entendez-vous-leco.html`) : elle marche, mais
Killian attend de toi un vrai geste de design, pas une retouche.

## Ce qui est fixe (plancher fonctionnel)

- Données : `base_finale.csv` + `invites_index.csv` (schémas détaillés dans
  `01-DONNEES-SCHEMAS.md` ; le contexte général est dans `00-CONTEXTE-PROJET.md`).
- Tout en **français**. Chaque épisode garde son lien d'écoute vers radiofrance.fr.
- Les capacités de la v1 sont un minimum à conserver : recherche plein texte (résumés
  longs et invités compris), filtres combinables thème → sous-thème / durée / années /
  série / invité, index des invités (tri alphabet, passages, profession), vue séries.
- **La durée est le critère central de Killian** : il veut les formats longs (≥ 45 min)
  et repérer/écarter les courts d'un geste. Ce fait doit rester saillant dans le design.
- Usage : personnel, sur ordinateur (Mac et Windows). La v1 est un fichier HTML unique
  autonome et hors ligne — c'est confortable pour lui, mais si tu as mieux à proposer,
  propose-le en expliquant les conséquences.

## Ce qui est ouvert (et c'est volontairement vague)

Direction esthétique, mise en page, hiérarchie de l'information, interactions,
visualisations éventuelles (frises, statistiques, parcours d'exploration…), ce que
devient la barre-signal de durée de la v1 — tout est discutable.

**Killian attend explicitement que tu sois force de proposition et que tu commences par
lui poser beaucoup de questions** pour cerner ses goûts et ses usages réels avant de
produire : comment il choisit un épisode, ce qu'il pense de la v1 (ce qu'il garderait,
ce qui l'ennuie), ses références visuelles, ambiance sombre ou claire, densité
d'information souhaitée, sur quel écran il s'en sert, etc. Interviewe-le, propose-lui
des directions contrastées, et itère avec lui plutôt que de livrer d'un bloc.
