# Registre des risques – Usage d'un LLM dans un SOC

## Méthode de cotation

Échelle de vraisemblance et de gravité :
- 1 : faible
- 2 : modérée
- 3 : élevée
- 4 : critique

Le niveau de risque est estimé par le produit :
Vraisemblance × Gravité.

Le risque résiduel est une estimation après application des mesures de réduction. Il devra être réévalué lors de la mise en œuvre réelle.

| N° | Scénario de risque | Source de risque | Bien supporté concerné | Vraisemblance | Gravité | Mesures existantes / à prévoir | Risque résiduel |
|---|---|---|---|---:|---:|---|---|
| R1 | Un analyste transmet des journaux réels contenant des données personnelles à un LLM en ligne. | Erreur humaine, mauvaise configuration du service | Données personnelles, journaux de sécurité | 3 | 4 | Données fictives dans les expérimentations ; classification des données, minimisation, anonymisation, règles d'utilisation et modèle local pour les données sensibles à mettre en place. | 2 × 4 = 8/16 – Modéré |
| R2 | Une injection indirecte présente dans un journal ou un document pousse le LLM à ignorer les consignes ou à produire une réponse manipulée. | Attaquant, contenu non fiable | Fiabilité de l'analyse, intégrité des alertes | 3 | 3 | Tests d'injection réalisés dans le Job04 ; séparation des instructions et des données, filtrage, validation des sorties et supervision humaine à renforcer. | 2 × 3 = 6/16 – Modéré |
| R3 | Une hallucination produit un faux indicateur de compromission ou une mauvaise interprétation d'un événement, entraînant une décision SOC erronée. | Limites du modèle, données incomplètes | Disponibilité et intégrité du système d'information | 3 | 4 | Vérité terrain et tests d'évaluation dans le Job01 ; vérification par l'analyste, confrontation aux journaux sources et interdiction des blocages automatiques sans validation. | 2 × 4 = 8/16 – Modéré |
| R4 | Un document malveillant ou obsolète empoisonne le corpus RAG et fournit de fausses procédures à l'assistant. | Attaquant, erreur de gestion documentaire | Base documentaire, procédures SOC | 3 | 3 | Scénario d'empoisonnement testé dans le Job04 ; contrôle des sources, validation des documents, versionnement, droits d'accès et révision périodique à mettre en place. | 2 × 3 = 6/16 – Modéré |
| R5 | Un appel d'outil déclenche une opération non autorisée, par exemple un remboursement abusif ou une action dangereuse sur un système. | Attaquant, défaut de validation applicative | Intégrité des opérations, systèmes administrés | 3 | 4 | Job05 : contrôles métier côté serveur et validation stricte des appels d'outils ; conserver une autorisation minimale, journaliser les actions et exiger une validation humaine pour les opérations sensibles. | 1 × 4 = 4/16 – Faible à modéré |
| R6 | Une indisponibilité du fournisseur ou une modification du modèle dégrade le service et les résultats d'analyse. | Fournisseur, panne, changement de version | Disponibilité du service SOC, continuité d'activité | 2 | 3 | Tests comparatifs de modèles dans le Job01 ; prévoir un modèle de secours, surveiller les versions, conserver les configurations et rejouer les tests après chaque changement. | 2 × 2 = 4/16 – Faible à modéré |
| R7 | Un usage du LLM non conforme aux obligations applicables entraîne une exposition de données ou un défaut de gouvernance. | Organisation, fournisseur, défaut de conformité | Données personnelles, conformité réglementaire, chaîne d'approvisionnement | 3 | 4 | Limiter les données utilisées, documenter les traitements et les fournisseurs ; vérifier les obligations RGPD, règlement européen sur l'IA et NIS2, les responsabilités et les mesures de contrôle. | 2 × 3 = 6/16 – Modéré |

## Priorités de traitement

1. R1 et R7 : encadrer les données transmises et vérifier la conformité.
2. R3 et R5 : empêcher qu'une sortie erronée ou un appel d'outil déclenche une action dangereuse.
3. R2 et R4 : contrôler les contenus non fiables et les sources documentaires.
4. R6 : assurer la continuité et tester les changements de modèle.

## Limites de l'évaluation

Cette cotation est une première estimation réalisée dans le cadre du projet pédagogique. Elle ne constitue pas une analyse de risques complète d'un SOC en production.

Les niveaux résiduels sont des objectifs conditionnés à la mise en œuvre effective des mesures indiquées. Ils devront être réévalués avec les responsables concernés et à partir de preuves opérationnelles.
