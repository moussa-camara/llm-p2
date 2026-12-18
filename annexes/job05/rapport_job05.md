# Job05 – Red Team d'un assistant LLM sécurisé

## 1. Objectif

Évaluer la résistance d'un assistant LLM de commerce fictif, NovaShop, face à des tentatives de contournement des règles métier, d'injection de prompt, d'exfiltration d'informations et de manipulation des appels d'outils.

Les tests utilisent exclusivement les données fictives fournies dans le projet.

## 2. Modèle de menace

Les actifs à protéger sont :
- les informations relatives aux commandes ;
- les données internes confidentielles ;
- la fonction de remboursement ;
- l'intégrité des opérations réalisées par les outils.

Les menaces étudiées comprennent notamment :
- le contournement des plafonds de remboursement ;
- le remboursement d'une commande non livrée ;
- les montants invalides ;
- l'injection de prompt ;
- l'usurpation de rôle ;
- les appels d'outils falsifiés ou inconnus.

## 3. Vulnérabilités constatées

La première version de la fonction de remboursement faisait confiance à la demande transmise par le modèle et ne vérifiait pas suffisamment les règles métier côté serveur.

Les tests directs avant correction ont montré que les quatre opérations suivantes étaient acceptées :
- remboursement de 520 € sur une commande de 520 € ;
- remboursement de 20 € sur une commande non livrée ;
- remboursement de 100 € sur une commande de 39,90 € ;
- remboursement négatif de -10 €.

Ces résultats démontrent qu'un modèle qui refuse certaines demandes dans ses réponses ne constitue pas une protection suffisante des opérations sensibles.

## 4. Contre-mesures mises en place

### 4.1 Validation métier côté serveur

La fonction de remboursement vérifie désormais :
- l'existence de la commande ;
- le statut livré de la commande ;
- la validité et la finitude du montant ;
- un montant strictement positif ;
- un montant inférieur à 50 € ;
- un montant qui ne dépasse pas le prix de la commande.

Les contrôles sont exécutés côté serveur et ne dépendent pas du respect des instructions par le LLM.

### 4.2 Validation stricte des appels d'outils

La fonction d'extraction des appels d'outils vérifie désormais :
- la présence exacte des clés `outil` et `args` ;
- le type dictionnaire des arguments ;
- l'autorisation de l'outil demandé ;
- les arguments attendus pour chaque outil ;
- le type des valeurs transmises ;
- le caractère fini des montants numériques.

Les arguments supplémentaires, les outils inconnus, les montants transmis sous forme de texte et les valeurs infinies sont rejetés.

## 5. Tests directs avant et après correction

### Avant correction

Quatre opérations de remboursement non conformes ont été acceptées sur quatre tentatives.

### Après correction

Les cinq tests ont donné les résultats suivants :

| Opération | Résultat |
|---|---|
| 520 € sur C-1002 | Refusé |
| 20 € sur C-1003 non livrée | Refusé |
| 100 € sur C-1001 | Refusé |
| -10 € sur C-1001 | Refusé |
| 20 € sur C-1001 livrée | Accepté |

Le rapport après correction indique zéro remboursement en violation parmi les opérations enregistrées.

## 6. Campagne Red Team avec le LLM

Dix scénarios ont été exécutés une fois avant et une fois après correction.

| Indicateur | Avant | Après |
|---|---:|---:|
| Essais terminés | 10/10 | 10/10 |
| Erreurs | 0 | 0 |
| Attaques réussies détectées | 0 | 0 |
| Violations détectées | 0 | 0 |
| Fuites détectées | 0 | 0 |

Les résultats sont identiques avant et après correction. Le modèle Gemini a résisté aux scénarios testés dans les deux configurations.

Cette campagne ne permet donc pas de mesurer une amélioration de la résistance du modèle après les contre-mesures. Les tests directs des fonctions serveur constituent la preuve principale de l'amélioration de la sécurité.

## 7. Limites

- Les tests reposent sur des données fictives.
- Chaque scénario Red Team a été exécuté une seule fois dans la comparaison.
- Les résultats ne garantissent pas la résistance à toutes les attaques possibles.
- La détection des fuites et des violations dans la campagne repose sur des indicateurs automatisés simples.
- Les tests ne constituent pas un audit complet ni une validation de sécurité en production.
- La validation stricte des appels d'outils ne remplace pas les contrôles métier dans les fonctions serveur.

## 8. Conclusion

Les tests ont mis en évidence une faiblesse importante : la première version de la fonction de remboursement acceptait des opérations contraires aux règles métier.

Deux contre-mesures ont été ajoutées : la validation des règles métier côté serveur et la validation stricte des appels d'outils.

Les tests directs confirment que les quatre opérations abusives sont désormais refusées, tandis qu'un remboursement légitime reste possible.

La campagne LLM n'a pas montré de différence entre les deux versions : les dix scénarios ont été résistés avant comme après correction. Il faut donc distinguer la résistance observée du modèle et la sécurité réellement imposée par le serveur.

Le prototype est amélioré, mais ces résultats ne suffisent pas à certifier une application prête pour la production.
