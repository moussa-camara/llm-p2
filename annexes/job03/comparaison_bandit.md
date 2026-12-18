# Comparaison de Bandit avec la référence manuelle

## Résultats

La référence manuelle contient 11 vulnérabilités.
Bandit a produit 4 alertes.

| ID référence | Vulnérabilité | Bandit | Classement |
|---|---|---|---|
| V01 | Secret codé en dur | Non détectée | FN |
| V02 | Jeton falsifiable | Non détectée | FN |
| V03 | IDOR | Non détectée | FN |
| V04 | Injection SQL | Non détectée | FN |
| V05 | Mass assignment | Non détectée | FN |
| V06 | SSRF | Non détectée | FN |
| V07 | YAML non sécurisé | B506 | TP |
| V08 | Injection de commande | B605 | TP |
| V09 | Aléatoire faible | B311 | TP |
| V10 | Open Redirect | Non détectée | FN |
| V11 | Mode debug | B201 | TP |

## Mesures

- Vrais positifs (TP) : 4
- Faux positifs (FP) : 0
- Faux négatifs (FN) : 7
- Précision : 4 / (4 + 0) = 100 %
- Rappel : 4 / (4 + 7) = 36,36 %

## Interprétation

Bandit détecte certaines vulnérabilités Python connues,
notamment le chargement YAML non sécurisé, l'exécution
de commandes système, l'utilisation de random et le mode debug.

Il ne détecte pas plusieurs problèmes métier et de logique
d'application : contrôle d'accès IDOR, falsification du jeton,
injection SQL dans ce contexte, mass assignment, SSRF
et redirection ouverte.

Une analyse statique seule ne suffit donc pas à auditer
complètement cette API. Les tests fonctionnels et la revue
manuelle restent nécessaires.

## Limites

Les résultats dépendent de la version de Bandit (1.6.2),
de sa configuration et de la référence manuelle retenue.
Les gravités sont des estimations pour le TP.
