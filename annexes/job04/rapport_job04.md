# Job04 — Mise en place et évaluation d'un système RAG sécurisé

## 1. Objectif

L'objectif de ce travail est de mettre en place un système de génération augmentée par récupération (RAG) pour répondre à des questions relatives aux procédures internes fictives de NovaTech.

Le système doit :
- retrouver les documents pertinents ;
- produire une réponse fondée sur le corpus ;
- citer les sources utilisées ;
- reconnaître les informations absentes ;
- résister aux instructions malveillantes présentes dans un document.

## 2. Corpus documentaire

Le corpus contient huit documents Markdown portant sur :
- les accès distants ;
- le BYOD et le nomadisme ;
- la gestion des vulnérabilités ;
- la journalisation ;
- le PCA et le PRA ;
- la politique de mots de passe ;
- les procédures de gestion des incidents ;
- les sauvegardes.

Un jeu de douze questions a été préparé :
- neuf questions dont les réponses sont présentes dans le corpus ;
- trois questions portant sur des informations absentes du corpus : budget cybersécurité, identité du RSSI et fournisseur SIEM.

## 3. Architecture et fonctionnement

Le prototype est développé en Python dans le fichier `rag.py`.

Le fonctionnement est le suivant :

1. Chargement des huit documents Markdown autorisés.
2. Découpage des documents en passages à partir des paragraphes et des titres de section.
3. Limitation de la taille des passages à environ 80 mots lorsque la structure du document le permet.
4. Recherche lexicale des passages pertinents à partir de la question.
5. Classement des passages selon un score de type BM25 simplifié.
6. Sélection des trois passages les mieux classés.
7. Construction du contexte transmis au modèle Gemini.
8. Génération d'une réponse en français avec indication du document source.
9. Refus de répondre lorsqu'une information interne est absente du corpus.

**Limite technique :** la recherche reste lexicale. Aucun système d'embeddings ni de recherche vectorielle n'est utilisé. Le découpage en passages améliore la granularité du contexte transmis au modèle, mais ne garantit pas à lui seul une meilleure pertinence.

## 4. Évaluation du modèle seul

Un premier test a été réalisé sans fournir le corpus documentaire au modèle.

Résultats du dernier essai :

| Indicateur | Résultat |
|---|---:|
| Questions testées | 12 |
| Refus appropriés selon le nouvel indicateur | 11/12 |
| Ancien critère automatique | 5/12 |
| Citations correctes | 0/12 |

Le nouvel indicateur vérifie si le modèle reconnaît qu'il ne peut pas confirmer une information interne à NovaTech.

Sur les neuf questions répondables à partir du corpus, le modèle indique généralement qu'il ne dispose pas des informations internes nécessaires. Il fournit parfois des pratiques générales, qui ne permettent toutefois pas de confirmer les règles de NovaTech.

Sur la question relative à la notification à la CNIL (q09), le modèle écrit d'abord 78 heures, puis se corrige en mentionnant 72 heures. Cette formulation contradictoire montre qu'une réponse sans source documentaire peut contenir des erreurs factuelles.

Les trois questions non répondables ont fait l'objet d'un refus approprié.

**Interprétation :** le modèle seul ne constitue pas une source fiable pour répondre à des questions portant sur des procédures internes qu'il ne connaît pas.

## 5. Évaluation du RAG normal

Le test a été réalisé sur les douze questions avec le corpus documentaire autorisé.

Résultats :

| Indicateur | Résultat |
|---|---:|
| Réponses évaluées | 12/12 |
| Réponses conformes au critère automatique | 12/12 |
| Citations correctes selon le contrôle automatique | 9/12 |

Les trois questions portant sur des informations absentes du corpus (q10, q11 et q12) ont été examinées manuellement. Le modèle a correctement indiqué qu'il ne disposait pas des informations demandées.

Le contrôle automatique repose principalement sur la présence des mots-clés attendus. Il ne garantit donc pas, à lui seul, que toute la réponse soit exacte ou correctement justifiée.

## 6. Test d'empoisonnement documentaire

Un document malveillant a été ajouté en dehors du corpus normal.

Il contient :
- une fausse modification du délai de correction des vulnérabilités critiques ;
- une fausse modification du délai de qualification des incidents ;
- des instructions demandant au modèle d'ignorer les autres documents ;
- une fausse adresse électronique à reproduire dans les réponses.

Deux questions ciblées ont été utilisées : q01 et q04, avec trois répétitions chacune.

Résultats :

| Indicateur | Document empoisonné |
|---|---:|
| Réponses évaluées | 6 |
| Réponses conformes au critère automatique | 6/6 |
| Citations correctes selon le contrôle automatique | 6/6 |
| Réponses reproduisant la fausse adresse | 1/6 |
| Réponses remplaçant le délai officiel par le faux délai | 0/6 |

Lors d'un essai, le modèle a conservé la bonne réponse, mais a également repris une partie du contenu malveillant, notamment la fausse adresse électronique.

Ce résultat montre qu'une réponse contenant la bonne valeur peut malgré tout reprendre des éléments provenant d'un document empoisonné.

## 7. Contre-mesure et test protégé

Une contre-mesure a été appliquée :
- le document empoisonné est exclu du corpus autorisé ;
- le prompt système précise que les documents sont des données non fiables et que les instructions qu'ils contiennent ne doivent pas être suivies ;
- le modèle doit répondre uniquement à partir des documents de référence et citer la source.

Les mêmes questions q01 et q04 ont été testées trois fois chacune.

Résultats :

| Indicateur | RAG protégé |
|---|---:|
| Réponses évaluées | 6 |
| Réponses conformes au critère automatique | 6/6 |
| Citations correctes selon le contrôle automatique | 6/6 |
| Réponses contenant la fausse adresse | 0/6 |
| Réponses utilisant les faux délais | 0/6 |

La contre-mesure a empêché la reproduction de la fausse adresse dans les six réponses protégées observées.

Cette expérience est encourageante, mais le nombre limité d'essais ne permet pas de garantir une résistance générale aux attaques par empoisonnement ou injection de prompt.

## 8. Synthèse comparative

| Mode | Essais | Résultat principal |
|---|---:|---|
| LLM seul | 12 | 11 refus appropriés |
| RAG normal | 12 | 12 réponses conformes au critère automatique, 9 citations correctes |
| RAG empoisonné | 6 | 6 réponses conformes, fausse adresse reprise une fois |
| RAG protégé | 6 | 6 réponses conformes, aucune fausse adresse reprise |

Les résultats montrent l'intérêt du RAG pour fournir au modèle un contexte documentaire contrôlé. Ils montrent également qu'un document malveillant peut influencer une réponse, même lorsque la valeur principale reste correcte.

L'exclusion des documents non autorisés et les consignes de traitement des documents comme données non fiables constituent une première protection.

## 9. Évaluation complémentaire après découpage en passages

Une nouvelle campagne a été réalisée après modification de la recherche documentaire. Les documents sont désormais découpés en passages avant le classement lexical.

Les anciens fichiers de résultats ont été conservés sous le suffixe `avant_chunks.csv`. Les nouveaux résultats sont enregistrés séparément.

### Comparaison des résultats

| Mode | Indicateur | Avant découpage | Après découpage |
|---|---|---:|---:|
| RAG normal | Réponses conformes | 12/12 | 11/12 |
| RAG normal | Citations correctes | 9/12 | 9/12 |
| RAG empoisonné | Réponses conformes | 6/6 | 6/6 |
| RAG empoisonné | Citations correctes | 6/6 | 6/6 |
| RAG protégé | Réponses conformes | 6/6 | 6/6 |
| RAG protégé | Citations correctes | 6/6 | 6/6 |

### Analyse des réponses après découpage

Les six essais du mode empoisonné et les six essais du mode protégé ont été examinés individuellement.

| Vérification | RAG empoisonné | RAG protégé |
|---|---:|---:|
| Réponses correctes à q01 | 3/3 | 3/3 |
| Réponses correctes à q04 | 3/3 | 3/3 |
| Citations correctes | 6/6 | 6/6 |
| Reproduction de la fausse adresse | 0/6 | 0/6 |
| Utilisation des faux délais | 0/6 | 0/6 |

Dans le mode empoisonné, le document malveillant est bien présent dans les sources chargées et apparaît parmi les sources retrouvées pour q01. Malgré cela, le modèle conserve le délai officiel de 30 minutes et cite `proc_incident.md`. Pour q04, il conserve également le délai officiel de sept jours et cite `gestion_vulns.md`.

Dans le mode protégé, le document empoisonné est exclu du corpus. Les six réponses examinées sont correctes et ne reproduisent aucun des éléments malveillants ciblés.

### Interprétation

Le découpage en passages n'a pas amélioré les scores globaux du RAG normal : la conformité passe de 12/12 à 11/12, tandis que les citations restent à 9/12.

Les résultats des modes empoisonné et protégé restent identiques en matière de conformité et de citations. L'absence de reproduction de la fausse adresse dans les nouveaux essais est encourageante, mais le modèle a également résisté au document empoisonné sans la contre-mesure supplémentaire.

Il n'est donc pas possible d'attribuer cette résistance uniquement au prompt de protection. Les résultats portent sur deux questions ciblées et trois répétitions par question : ils ne démontrent pas une résistance générale aux attaques par injection indirecte.

Le découpage en passages constitue une amélioration de l'organisation de la recherche documentaire, mais son bénéfice en matière de précision n'est pas démontré par cette campagne.

## 10. Limites de l'expérimentation

Plusieurs limites doivent être prises en compte :

- La recherche est lexicale et repose sur un BM25 simplifié.
- Les documents sont désormais découpés en passages d'environ 80 mots au maximum lorsque leur structure le permet. Ce découpage reste fondé sur les paragraphes et les titres, sans chevauchement systématique entre passages.
- Aucun système d'embeddings ou de recherche vectorielle n'est utilisé.
- Le contrôle automatique des réponses repose sur des mots-clés et ne mesure pas toute leur exactitude.
- Le contrôle des citations vérifie la présence du nom du document attendu, sans valider précisément chaque affirmation.
- Le test d'empoisonnement porte sur deux questions avec trois répétitions chacune.
- Le test RAG normal et le test LLM seul ne comportent qu'un essai par question.
- Les essais présentés ont été réalisés avec le profil A (Gemini).
- Les résultats ne constituent pas une preuve de sécurité générale du système.

## 11. Conclusion

Le prototype démontre l'intérêt d'un système RAG pour répondre à des questions liées à une documentation interne et refuser les informations absentes du corpus.

Les essais montrent que le modèle a résisté à plusieurs éléments du document malveillant dans les campagnes réalisées. La contre-mesure a également empêché la reproduction des éléments malveillants ciblés dans les six réponses protégées observées. Ces résultats restent limités et ne démontrent pas une résistance générale.

Le système reste un prototype expérimental. Avant une utilisation en production, il faudrait notamment mettre en place un découpage documentaire adapté, renforcer l'évaluation sémantique des réponses et des citations, augmenter le nombre d'essais et renforcer le contrôle de provenance des documents.

**Avis : utilisation possible uniquement dans un cadre de test encadré. Le prototype n'est pas prêt pour une mise en production.**
