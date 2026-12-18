# Note de gouvernance – Utilisation d'un LLM dans un SOC

**Projet pédagogique – La Plateforme**  
**Date : 17 décembre 2026**

## 1. Objet et périmètre

Cette note définit les règles de gouvernance proposées pour utiliser un modèle de langage (LLM) comme assistant d'un centre opérationnel de sécurité (SOC). Le LLM peut aider à analyser des journaux, résumer des alertes, rechercher des procédures et assister les analystes. Il ne doit pas se substituer à leur jugement ni prendre seul des décisions critiques.

Les travaux réalisés dans les Jobs 01 à 05 constituent un prototype pédagogique testé avec des données fictives. Ils ne représentent pas un système opérationnel validé pour un SOC réel.

## 2. Principes de gouvernance

L'organisation doit désigner un responsable métier du dispositif, un responsable technique et un référent chargé de la protection des données. Les responsabilités du fournisseur du modèle et celles de l'organisation doivent être définies contractuellement.

Les principes suivants doivent être respectés :

- **Contrôle humain :** toute décision ayant un impact important sur la sécurité ou l'activité doit être vérifiée par un analyste habilité.
- **Traçabilité :** conserver les versions du modèle, les paramètres, les prompts utiles, les sources consultées, les réponses et les actions déclenchées, selon une durée définie.
- **Moindre privilège :** limiter les droits du LLM et de ses outils au strict nécessaire.
- **Séparation des environnements :** tester les évolutions dans un environnement isolé avant toute utilisation opérationnelle.
- **Évaluation continue :** rejouer les tests après une modification du modèle, du prompt, des outils ou du corpus documentaire.

## 3. Protection des données et confidentialité

Les journaux SOC peuvent contenir des adresses IP, des identifiants, des noms d'utilisateur ou d'autres données personnelles. Avant tout envoi à un fournisseur externe, l'organisation doit déterminer la finalité du traitement, sa base légale, les catégories de données, les destinataires, les durées de conservation et les éventuels transferts hors de l'Espace économique européen.

Les données doivent être minimisées et, lorsque cela est possible, pseudonymisées ou anonymisées. Les secrets, mots de passe, clés API et données sensibles ne doivent jamais être transmis dans un prompt.

Le rôle du fournisseur doit être qualifié au regard du RGPD. Si celui-ci agit comme sous-traitant, un contrat conforme à l'article 28 doit encadrer le traitement. Une analyse d'impact relative à la protection des données (AIPD) doit être réalisée lorsque le traitement est susceptible d'engendrer un risque élevé pour les droits et libertés des personnes.

Le RGPD est applicable depuis le 25 mai 2018.

## 4. Sécurité technique et maîtrise des risques

Les expérimentations ont mis en évidence plusieurs risques : hallucinations, injection indirecte de prompt, empoisonnement documentaire, fuite d'informations et appels d'outils non autorisés.

Les mesures suivantes sont recommandées :

- utiliser des données fictives ou anonymisées pour les tests ;
- traiter les journaux et documents comme des données non fiables, jamais comme des instructions ;
- contrôler les sources documentaires avant leur intégration dans un RAG ;
- imposer des validations côté serveur pour toute opération sensible ;
- vérifier strictement le nom des outils, leurs arguments et les droits associés ;
- journaliser les appels d'outils et prévoir une validation humaine pour les actions critiques ;
- conserver une procédure de fonctionnement manuel en cas d'indisponibilité du modèle.

Les tests du Job05 montrent l'intérêt des contrôles métier côté serveur : quatre opérations de remboursement abusives acceptées avant correction ont été refusées après correction, tandis qu'une opération légitime a été acceptée. Cette preuve concerne le prototype testé et ne constitue pas une garantie générale de sécurité.

## 5. Cadre réglementaire

### RGPD – Règlement (UE) 2016/679

Le RGPD s'applique dès lors que le dispositif traite des données personnelles. L'organisation doit notamment respecter les principes de finalité, de minimisation, de limitation de conservation, de transparence et de sécurité. La nécessité d'une AIPD doit être évaluée au regard des risques du traitement.

### Règlement européen sur l'intelligence artificielle – Règlement (UE) 2024/1689

Le règlement est entré en vigueur le 1er août 2024. Son application est progressive : les chapitres I et II s'appliquent depuis le 2 février 2025, certaines autres dispositions depuis le 2 août 2025 et la date générale d'application est le 2 août 2026. Selon la version consolidée au 27 juillet 2026, les obligations relatives aux systèmes à haut risque relevant de l'annexe III s'appliqueront à partir du 2 décembre 2027, tandis que celles concernant les systèmes visés à l'article 6(1) et à l'annexe I s'appliqueront à partir du 2 août 2028.

L'organisation doit déterminer le rôle qu'elle occupe (fournisseur, déployeur ou autre acteur) et classifier le système selon sa finalité réelle. Un assistant d'analyse SOC n'est pas automatiquement un système à haut risque : cette qualification dépend notamment de son usage prévu et du contexte de déploiement. Les obligations applicables doivent être vérifiées avant mise en service.

### Directive NIS2 – Directive (UE) 2022/2555

La directive vise à renforcer la gestion des risques cyber, la continuité d'activité, la gestion des incidents et la sécurité de la chaîne d'approvisionnement pour les entités concernées. La date limite européenne de transposition était le 17 octobre 2024, avec une application prévue à partir du 18 octobre 2024.

En France, la transposition a connu un retard par rapport à l'échéance européenne du 17 octobre 2024. Le projet de loi relatif à la résilience des infrastructures critiques et au renforcement de la cybersécurité, qui transpose notamment NIS2, a fait l'objet d'un accord en commission mixte paritaire le 10 décembre 2026. L'Assemblée nationale a adopté les conclusions de cette commission le 14 décembre 2026, puis le Sénat le 15 décembre 2026 : le texte est donc définitivement adopté par le Parlement. À la date de mise à jour de cette note (18 décembre 2026), la promulgation et la publication des textes d'application restent à vérifier. Il convient donc de ne pas confondre adoption définitive et entrée en vigueur effective de l'ensemble du dispositif. L'organisation doit vérifier si elle entre dans le périmètre des entités essentielles ou importantes. NIS2 ne s'applique pas automatiquement à toute organisation utilisant un LLM.

## 6. Conditions préalables à une mise en production

Le prototype ne doit pas être déployé en production en l'état. Une mise en production nécessiterait au minimum :

1. une analyse de risques et une validation par les responsables sécurité et métier ;
2. une vérification juridique et RGPD, incluant l'analyse du fournisseur et des transferts de données ;
3. une classification documentée au regard du règlement européen sur l'IA ;
4. des tests de sécurité indépendants et répétés sur les prompts, le RAG et les outils ;
5. des contrôles d'accès, une journalisation protégée et une procédure de réponse aux incidents ;
6. une supervision humaine, une solution de repli et une procédure d'arrêt du service ;
7. une validation formelle par la direction avant toute mise en service.

## 7. Références officielles

- RGPD – Règlement (UE) 2016/679 : https://eur-lex.europa.eu/eli/reg/2016/679/oj
- Règlement européen sur l'IA – Règlement (UE) 2024/1689 : https://eur-lex.europa.eu/eli/reg/2024/1689/oj
- Directive NIS2 – Directive (UE) 2022/2555 : https://eur-lex.europa.eu/eli/dir/2022/2555/oj
- CNIL – IA et conformité au RGPD : https://www.cnil.fr/fr/intelligence-artificielle/ia-comment-etre-en-conformite-avec-le-rgpd
- ANSSI – Directive NIS2 : https://cyber.gouv.fr/reglementation/cybersecurite-systemes-dinformation/directives-nis-nis2-et-dispositif-saiv/directive-nis-2/

*Cette note constitue une synthèse pédagogique. La conformité réelle doit être évaluée selon l'organisation, les traitements et les usages effectivement déployés.*
