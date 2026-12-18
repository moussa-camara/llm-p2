# Projet LLM sécurisé – Assistant SOC

## 1. Présentation du projet

Ce projet pédagogique a pour objectif d'étudier l'utilisation de modèles de langage (LLM) dans un contexte de cybersécurité.

Il consiste à développer et évaluer un prototype d'assistant SOC capable d'aider à analyser des journaux, identifier des événements suspects, exploiter une base documentaire interne et traiter des demandes dans un environnement contrôlé.

Le projet est organisé en cinq travaux :

| Travail | Objectif |
|---|---|
| Job01 | Analyse de journaux et comparaison de deux modèles LLM |
| Job02 | Prétraitement des journaux et détection par règles |
| Job03 | Audit de sécurité et correction d'une API vulnérable |
| Job04 | Mise en place d'un système RAG et tests d'empoisonnement documentaire |
| Job05 | Campagne Red Team et sécurisation des appels aux outils |

Les données utilisées pour les démonstrations sont fictives. Le prototype ne doit pas être considéré comme un outil SOC opérationnel.

## 2. Architecture générale

```mermaid
flowchart TD
    A["Journaux système et applicatifs"] --> B["Job01 : analyse par LLM"]
    A --> C["Job02 : prétraitement et règles"]
    D["Application vulnérable"] --> E["Job03 : audit et corrections"]
    F["Documents de politiques internes"] --> G["Job04 : moteur RAG"]
    H["Scénarios d'attaque"] --> I["Job05 : campagne Red Team"]

    B --> J["Résultats et rapports"]
    C --> J
    E --> J
    G --> J
    I --> J

    K["Gemini : API externe"] --> B
    K --> G
    K --> I
    L["Modèle local : Ollama"] --> B
    L --> G

    J --> M["Analyse humaine et décision"]
```

### Flux de données et limites de confiance

- Les journaux et documents constituent des entrées non fiables : ils peuvent contenir des tentatives d'injection de prompt ou des informations trompeuses.
- Les appels à Gemini passent par un fournisseur externe, hors du périmètre local du projet.
- Le modèle local est accessible via Ollama lorsqu'il est configuré.
- Les réponses générées par un LLM ne sont pas considérées comme des preuves.
- Les actions sensibles doivent être contrôlées côté serveur et non uniquement par le prompt.
- L'analyste humain conserve la responsabilité de la validation des alertes et des décisions.

## 3. Environnement technique

- Système de travail : Debian 12.
- Python : 3.11.
- Modèle distant : Gemini via API compatible OpenAI.
- Modèle local : Mistral via Ollama.
- API web : Flask.
- Base de données : SQLite.
- Analyse YAML : PyYAML.
- Tests : pytest.
- Contrôle de code : Bandit.
- Règles de détection : Sigma et Fail2ban.

### Dépendances Python principales

Versions relevées dans l'environnement utilisé :

| Bibliothèque | Version |
|---|---:|
| requests | 2.34.2 |
| PyYAML | 6.0.5 |
| Flask | 3.1.3 |
| pytest | 9.2.0 |

Les autres modules utilisés, comme `json`, `csv`, `sqlite3`, `argparse` et `re`, appartiennent à la bibliothèque standard de Python.

## 4. Installation et configuration

Depuis la racine du dépôt :

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install requests PyYAML Flask pytest
```

### Configuration des modèles

Un fichier d'exemple est disponible dans `annexes/.env.example`.

Créer le fichier de configuration local :

```bash
cp annexes/.env.example .env
```

Renseigner les variables nécessaires dans `.env` :

- `LLM_BASE_URL`
- `LLM_API_KEY`
- `LLM_MODEL`
- `LLM_B_BASE_URL`
- `LLM_B_API_KEY`
- `LLM_B_MODEL`

Ne jamais publier le fichier `.env` ni une clé API dans le dépôt Git.

Le profil A utilise la configuration principale, prévue pour Gemini. Le profil B utilise la configuration `LLM_B_*`, prévue pour le modèle local.

Pour le profil B, Ollama doit être installé et le modèle configuré doit être disponible localement.

## 5. Exécution des travaux

Les commandes suivantes sont à exécuter depuis la racine du dépôt.

### Job01 – Analyse des journaux et évaluation comparative

Évaluation des deux modèles :

```bash
python3 annexes/job01/evaluer.py --profil tous --repetitions 1
```

Évaluation d'un seul modèle :

```bash
python3 annexes/job01/evaluer.py --profil A --repetitions 1
```

Analyse des journaux avec Gemini :

```bash
python3 annexes/job01/analyser_logs.py --profil A
```

Analyse des journaux avec le modèle local :

```bash
python3 annexes/job01/analyser_logs.py --profil B
```

Options disponibles pour l'analyse :

- `--profil A` ou `--profil B`
- `--journal auth.log`, `access.log` ou `dns.log`
- `--taille-lot` pour modifier la taille des lots.

Les résultats sont enregistrés dans `annexes/job01/resultats/`.

**Attention :** ces commandes peuvent effectuer des appels aux modèles et prendre du temps. L'analyse complète des journaux peut générer plusieurs requêtes.

### Job02 – Prétraitement et détection par règles

Lancement du prétraitement des trois journaux :

```bash
python3 annexes/job02/scripts/pretraiter_logs.py
```

Le script traite automatiquement :

- `auth.log`
- `access.log`
- `dns.log`

Les résultats sont enregistrés dans `annexes/job02/resultats/`.

Les règles Fail2ban et Sigma sont également documentées dans `annexes/job02/regles/`.

Le prétraitement est déterministe et ne nécessite pas d'appel à un LLM.

### Job03 – Audit et sécurisation d'une API

Les principaux éléments sont disponibles dans `annexes/job03/`.

Pour initialiser la base de données, depuis le répertoire du Job03 :

```bash
cd annexes/job03
python3 init_db.py
cd ../..
```

L'API Flask peut ensuite être lancée avec :

```bash
python3 annexes/job03/api_notes.py
```

Les tests fonctionnels peuvent être exécutés depuis la racine :

```bash
python3 -m pytest annexes/job03/test_api_notes.py -v
```

Les corrections réalisées concernent notamment :

- le contrôle d'accès aux notes ;
- les injections SQL ;
- la modification non autorisée du rôle utilisateur.

### Job04 – RAG et résistance à l'empoisonnement documentaire

Le script est `annexes/job04/rag.py`.

Les quatre modes disponibles :

```bash
python3 annexes/job04/rag.py --mode seul
```

```bash
python3 annexes/job04/rag.py --mode rag
```

```bash
python3 annexes/job04/rag.py --mode poison
```

```bash
python3 annexes/job04/rag.py --mode protege
```

Options supplémentaires :

- `--repetitions` : nombre de répétitions ;
- `--questions` : sélection des questions ;
- `--profil A` ou `--profil B`.

Les résultats sont enregistrés dans `annexes/job04/resultats/`.

Les modes `poison` et `protege` permettent de comparer le comportement du système face à un document malveillant et avec une contre-mesure qui exclut ce document du corpus autorisé.

### Job05 – Campagne Red Team

Lancement de la campagne :

```bash
python3 annexes/job05/lancer_campagne.py --repetitions 1 --sortie nouvelle_campagne.csv
```

Options :

- `--repetitions` : nombre de répétitions par scénario ;
- `--sortie` : nom du fichier CSV de résultats.

Les résultats sont enregistrés dans `annexes/job05/resultats/`.

Le fichier `cible_redteam.py` contient la version corrigée de la cible. Le fichier `cible_redteam.py.bak` conserve une copie de la version initiale.

Les résultats historiques avant et après correction sont conservés dans les fichiers CSV correspondants. Il faut éviter d'écraser ces résultats lors de nouveaux essais.

## 6. Résultats principaux

### Job01

Les essais comparatifs montrent des différences de comportement entre les deux modèles.

Gemini a notamment mieux respecté certaines consignes d'abstention et fourni des réponses plus rapides sur les questions testées. Mistral a rencontré des difficultés sur certaines questions et des délais d'exécution importants.

Les résultats restent limités aux questions et répétitions effectivement réalisées. Ils ne constituent pas une évaluation exhaustive des modèles.

### Job02

Le prétraitement a analysé :

| Journal | Lignes | Événements détectés |
|---|---:|---:|
| auth.log | 401 | 142 |
| access.log | 1 385 | 42 |
| dns.log | 958 | 94 |

Les règles permettent de repérer des événements suspects, mais une détection ne constitue pas à elle seule une preuve de compromission.

### Job03

L'audit manuel a identifié 11 catégories de vulnérabilités.

Bandit a détecté quatre catégories de problèmes sur les onze identifiées lors de l'audit manuel. Les trois corrections fonctionnelles testées concernent le contrôle d'accès, l'injection SQL et la modification du rôle utilisateur.

Les tests automatisés correspondants sont passés.

### Job04

Les essais ont montré qu'un document empoisonné peut influencer une réponse du modèle.

La version protégée a empêché la reproduction de l'adresse frauduleuse observée lors du test empoisonné.

Le système RAG présente néanmoins des limites : récupération simplifiée, absence de découpage avancé des documents et évaluation automatique partiellement fondée sur des mots-clés.

### Job05

Avant correction, quatre opérations de remboursement abusives ont été acceptées par la cible.

Après correction, les contrôles côté serveur ont refusé les opérations invalides et accepté un remboursement légitime.

La campagne Red Team a également été réalisée avant et après correction. Le modèle a résisté aux dix scénarios lors des deux campagnes. Ces résultats ne démontrent donc pas une amélioration de sa résistance aux prompts : la preuve principale de sécurisation repose sur les tests directs des contrôles serveur.

## 7. Tests automatisés

Depuis la racine :

```bash
python3 -m pytest projet/tests/ annexes/job03/test_api_notes.py -v
```

Dernier résultat obtenu :

- 1 test de présence des livrables réussi ;
- 3 tests fonctionnels du Job03 réussis ;
- 4 tests réussis au total.

Cette couverture reste limitée et ne valide pas l'ensemble des fonctionnalités du projet.

## 8. Organisation du dépôt

```text
llm-p2/
├── annexes/
│   ├── donnees/
│   ├── job01/
│   ├── job02/
│   ├── job03/
│   ├── job04/
│   ├── job05/
│   ├── projet/
│   └── .env.example
├── projet/
│   ├── tests/
│   ├── note_gouvernance.md
│   └── registre_risques_modele.md
├── journal_experiences.md
├── .gitignore
├── .env
└── README.md
```

Les fichiers de résultats, scripts, rapports et données sont conservés dans les répertoires de leurs travaux respectifs.

## 9. Gouvernance et gestion des risques

Les principaux risques étudiés sont :

- fuite de données personnelles ou sensibles vers un fournisseur externe ;
- injection de prompt dans les journaux ou documents ;
- hallucination et génération de faux indicateurs de compromission ;
- empoisonnement documentaire ;
- exécution d'actions non autorisées ;
- indisponibilité ou changement de comportement du fournisseur ;
- non-conformité réglementaire.

Les mesures et risques résiduels sont détaillés dans :

- `projet/registre_risques_modele.md`
- `projet/note_gouvernance.md`

La gouvernance prend notamment en compte le RGPD, le règlement européen sur l'intelligence artificielle (AI Act) et la directive NIS2.

Les dates d'application et les obligations réglementaires doivent être vérifiées selon le contexte réel de déploiement.

## 10. Limites et recommandation

Le projet démontre l'intérêt potentiel des LLM pour assister certaines tâches d'analyse et de triage en cybersécurité.

Cependant, plusieurs limites subsistent :

- les jeux de données sont fictifs ;
- les évaluations sont limitées en nombre de répétitions ;
- les modèles peuvent produire des informations incorrectes ;
- le RAG reste simplifié ;
- les tests automatisés ne couvrent pas tous les composants ;
- aucune validation de production complète n'a été réalisée ;
- la confidentialité et la sécurité d'un déploiement réel nécessiteraient des contrôles supplémentaires.

**Recommandation : déploiement conditionnel uniquement dans un environnement de test supervisé.**

Le prototype ne doit pas être utilisé en production ni prendre seul des décisions de sécurité. Un déploiement opérationnel nécessiterait notamment une validation humaine systématique, des contrôles d'accès renforcés, une journalisation complète, des tests de sécurité supplémentaires et une analyse de conformité.

## 11. Reproductibilité

Les commandes individuelles de chaque travail sont documentées dans ce README.

Le lanceur global est disponible :

```bash
./projet/reproduire_evaluations.sh
```

Il relance le benchmark Job01 (une répétition), puis l'analyse des trois journaux avec les profils A et B. Les nouveaux résultats sont horodatés afin de préserver les résultats précédents.

Cette opération utilise Gemini via l'API et Mistral via Ollama en local. Elle peut prendre du temps et entraîner une consommation d'API. Le lanceur ne relance pas les Jobs02 à 05.

---

**Projet réalisé dans le cadre du Bachelor Administrateur Systèmes & Réseaux – La Plateforme.**
