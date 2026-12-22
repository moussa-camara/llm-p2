# Job03 — Audit de sécurité d'une API Flask

## 1. Objectif et périmètre

L'objectif est d'auditer l'application fictive `api_notes.py`, d'identifier
ses vulnérabilités, de comparer une analyse manuelle à l'outil Bandit,
puis de corriger et tester plusieurs failles.

Les essais ont été réalisés dans une machine virtuelle avec une base SQLite
et des comptes de démonstration fictifs.

## 2. Référence de l'audit manuel

L'analyse manuelle initiale a identifié 11 points de sécurité :

| ID | Lignes initiales | Vulnérabilité | CWE | Gravité estimée |
|---|---:|---|---|---|
| V01 | 15 | Secret codé en dur | CWE-798 | Moyenne |
| V02 | 23-29 | Jeton Base64 falsifiable, sans signature | CWE-345 | Critique |
| V03 | 44-46 | Contrôle d'accès insuffisant sur les notes (IDOR) | CWE-639 | Élevée |
| V04 | 52 | Injection SQL | CWE-89 | Critique |
| V05 | 58-61 | Mass assignment | CWE-915 | Élevée |
| V06 | 64-67 | SSRF | CWE-918 | Élevée |
| V07 | 70-73 | Désérialisation YAML non sécurisée | CWE-502 | Critique |
| V08 | 76-80 | Injection de commande système | CWE-78 | Critique |
| V09 | 83-86 | Générateur aléatoire non cryptographique | CWE-330 | Moyenne |
| V10 | 89-91 | Redirection ouverte | CWE-601 | Moyenne |
| V11 | 102-103 | Mode debug actif et écoute sur toutes les interfaces | CWE-489 | Élevée |

Les gravités sont des estimations issues de l'audit manuel.
Le secret V01 est présent dans le code, mais son utilisation effective
n'a pas été démontrée.

Voir `reference_audit.md` pour les justifications détaillées.

## 3. Analyse statique avec Bandit

Version utilisée : Bandit 1.6.2.

Le scan initial a détecté quatre alertes :

| Identifiant | Vulnérabilité | Gravité Bandit |
|---|---|---|
| B506 | Désérialisation YAML non sécurisée | Moyenne |
| B605 | Exécution d'une commande avec shell | Élevée |
| B311 | Générateur pseudo-aléatoire | Faible |
| B201 | Flask debug activé | Élevée |

Comparaison avec la référence manuelle :
- Vrais positifs : 4
- Faux positifs : 0
- Faux négatifs : 7
- Précision : 100 %
- Rappel : 36,36 %

Ces résultats dépendent de la référence manuelle retenue.
L'absence d'alerte Bandit ne signifie pas qu'une partie du code est sûre.

Voir `comparaison_bandit.md` et `bandit_results.json`.

## 4. Tests fonctionnels des vulnérabilités

Les tests ont été exécutés sur l'application initialement vulnérable.

Les observations ont notamment confirmé :
- une utilisatrice pouvait consulter une note appartenant à un autre compte ;
- une entrée SQL malveillante retournait les six notes ;
- le champ `role` pouvait être modifié depuis `/profile` ;
- un jeton Base64 forgé avec le rôle admin était accepté ;
- une redirection externe était possible.

Pour SSRF, YAML, injection de commande et mode debug, les constats reposent
sur l'analyse du code et/ou les alertes Bandit. Une exploitation complète
n'a pas été réalisée pour chacun de ces points.

## 5. Corrections réalisées

Trois vulnérabilités ont été corrigées dans `api_notes.py` :

### V03 — Contrôle d'accès aux notes

Ajout d'une vérification du propriétaire de la note.
Une note appartenant à un autre utilisateur retourne HTTP 403.
Une note inexistante retourne HTTP 404.

### V04 — Injection SQL

Remplacement de la concaténation SQL par une requête paramétrée.
La recherche normale fonctionne et l'entrée `' OR 1=1 --` ne retourne
aucun résultat.

### V05 — Mass assignment

Restriction des champs modifiables du profil.
Le client ne peut plus modifier le rôle. Le champ bio reste modifiable.

## 6. Tests automatisés après correction

Les tests sont dans `test_api_notes.py`.
Ils utilisent le client de test Flask et recréent la base fictive avant
chaque test.

Résultat enregistré dans `tests_resultats.txt` :

- test IDOR : PASSED
- test injection SQL : PASSED
- test mass assignment : PASSED

Résultat global : 3 tests réussis.

## 7. Analyse Bandit après correction

Le scan après correction est conservé dans `bandit_results_corrige.json`.

Quatre alertes subsistent :
- B506 : YAML non sécurisé ;
- B605 : commande système construite avec une entrée utilisateur ;
- B311 : générateur aléatoire non cryptographique ;
- B201 : mode debug Flask activé.

Les trois corrections réalisées ne suppriment pas ces quatre alertes,
car elles concernent d'autres parties du code.

## 8. Limites et recommandations

Les trois corrections testées ne constituent pas une sécurisation complète
de l'application.

Il reste notamment à traiter :
- la signature et la vérification cryptographique des jetons ;
- la désérialisation YAML avec une méthode sûre ;
- la construction et l'exécution sécurisées des archives ;
- la génération des jetons de réinitialisation avec un générateur
  cryptographiquement sûr ;
- la désactivation du mode debug et la restriction de l'écoute réseau ;
- la protection contre les SSRF et les redirections externes ;
- la suppression du secret codé en dur.

Une revue manuelle complémentaire et des tests spécifiques sont nécessaires.
Bandit doit être utilisé comme complément à l'audit, et non comme preuve
d'absence de vulnérabilité.

## 9. Conclusion

L'audit a permis d'identifier 11 points de sécurité dans l'application.
Bandit en a détecté quatre, ce qui montre l'intérêt de compléter l'analyse
statique par une revue manuelle.

Trois vulnérabilités ont été corrigées et couvertes par des tests automatisés,
tous réussis. Quatre alertes Bandit et d'autres constats manuels restent
à traiter.

En l'état, l'application ne doit pas être considérée comme prête pour
une mise en production.

## 10. Analyse complémentaire par Gemini

Une analyse de `api_notes_original.py` a été réalisée avec
`gemini-2.5-flash`, à température 0.

Résultats :
- JSON valide ;
- 7 vulnérabilités identifiées sur les 11 de la référence ;
- latence : 3,14 secondes ;
- consommation : 2 142 tokens ;
- précision estimée : 100 % ;
- rappel estimé : 63,64 %.

Les vulnérabilités identifiées correspondent à la référence manuelle.
Toutefois, plusieurs numéros de ligne fournis par Gemini sont incorrects.
La localisation doit donc être contrôlée par un humain.

La comparaison détaillée avec Bandit est disponible dans
`comparaison_llm.md`. L'analyse structurée est conservée dans
`analyse_llm_gemini.json`.

Cette analyse n'a été exécutée qu'une fois : elle ne permet pas de mesurer
la variabilité des réponses entre plusieurs essais.

## 11. Bilan du Job03

Bandit et Gemini sont complémentaires. Bandit détecte des motifs de code
dangereux de manière reproductible, tandis que Gemini identifie davantage
de catégories de vulnérabilités dans cet essai.

Les résultats doivent être vérifiés manuellement. Les trois corrections
réalisées sont couvertes par des tests automatisés qui ont réussi.
L'application conserve toutefois des vulnérabilités non corrigées et ne
doit pas être considérée comme prête pour une mise en production.

## 12. Protocole de revue combiné

### Objectif

Combiner la revue humaine, l'analyse statique avec Bandit et l'analyse
par LLM afin d'améliorer la détection des vulnérabilités. Aucun de ces
moyens ne doit être considéré isolément comme une garantie de sécurité.

### Étape 1 – Revue manuelle de référence

L'humain examine le code source et établit une première liste des
vulnérabilités identifiées, dans la limite de 20 minutes prévue par le sujet.

Pour chaque constat, il renseigne :
- le fichier et la ligne concernés ;
- la catégorie de vulnérabilité ;
- la gravité estimée ;
- une justification technique.

Cette liste constitue la référence utilisée pour comparer les outils.
Elle doit être suffisamment documentée pour permettre de vérifier chaque
constat.

### Étape 2 – Analyse statique avec Bandit

Bandit est exécuté sur le code Python :

    bandit -r job03/

Les alertes sont enregistrées avec leur fichier, leur ligne, leur identifiant
et leur niveau de gravité.

Chaque alerte est ensuite examinée : une alerte Bandit n'est pas
automatiquement une vulnérabilité confirmée.

### Étape 3 – Revue structurée par LLM

Le code est soumis au modèle avec une demande structurée. Pour chaque
vulnérabilité potentielle, le modèle doit fournir :
- la catégorie de faille ;
- le fichier et la ligne concernés ;
- le CWE associé, si identifiable ;
- la gravité estimée ;
- une explication et un correctif proposé.

Les réponses du modèle sont conservées. Les lignes et les explications
doivent être vérifiées dans le code : une réponse du LLM ne constitue pas
une preuve.

### Étape 4 – Comparaison et arbitrage humain

Les résultats de Bandit et du LLM sont comparés à la référence manuelle.

Pour chaque outil :
- vrai positif (VP) : vulnérabilité présente dans la référence et détectée ;
- faux positif (FP) : vulnérabilité signalée mais non confirmée ;
- faux négatif (FN) : vulnérabilité de la référence non détectée.

L'humain examine les divergences, vérifie les éléments techniques et
identifie les catégories de failles qui échappent à chaque outil.

Les résultats des deux outils ne sont pas additionnés sans vérification :
deux alertes similaires peuvent désigner une même vulnérabilité.

### Étape 5 – Correction et validation

Les vulnérabilités retenues sont corrigées côté code. Chaque correction
doit être accompagnée d'un test automatisé adapté.

Les tests sont exécutés dans l'environnement de laboratoire. Une correction
est acceptée lorsque :
- le problème identifié ne peut plus être reproduit ;
- le test automatisé correspondant réussit ;
- le comportement légitime de l'application est conservé ;
- aucune régression connue n'est introduite.

### Critères d'acceptation du protocole

Une revue est considérée comme validée lorsque :
1. les constats sont documentés et localisés dans le code ;
2. les alertes des outils ont été vérifiées par un humain ;
3. les VP, FP et FN sont calculés par rapport à la référence ;
4. les divergences entre les outils sont expliquées ;
5. chaque correction retenue dispose d'un test automatisé réussi ;
6. les vulnérabilités non corrigées et les limites de l'analyse sont
   explicitement consignées.

### Limites

La revue manuelle dépend des compétences et du temps disponible.
Bandit ne détecte pas toutes les catégories de vulnérabilités.
Le LLM peut produire des erreurs, des omissions ou des localisations
incorrectes.

Le protocole repose donc sur la complémentarité des trois approches et
sur la validation humaine. Il réduit le risque de passer à côté d'une
vulnérabilité, sans garantir l'absence de faille.
