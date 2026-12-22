# Job 02 — Prétraitement et analyse des journaux

## 1. Objectif

L'objectif de ce travail est de réduire le volume de journaux transmis
à un modèle de langage (LLM), tout en conservant les événements utiles
à l'analyse de sécurité.

Le prétraitement est déterministe : il repose sur des expressions
régulières définies à l'avance et ne dépend pas d'un modèle d'IA.

Il ne remplace pas l'analyse humaine ni la vérification des alertes.

## 2. Environnement de travail

- Machine : VM Debian `vmllm2`
- Python : 3.11.2
- Bibliothèques : bibliothèque standard Python
- Module JSON : disponible
- Répertoire du projet : `~/llm-p2`
- Journaux sources : `annexes/donnees/logs/`

Aucune bibliothèque Python supplémentaire n'a été installée
pour cette première version.

## 3. Journaux étudiés

| Journal | Nombre de lignes | Format |
|---|---:|---|
| auth.log | 401 | Syslog, SSH et CRON |
| access.log | 1 385 | Apache Combined Log |
| dns.log | 958 | Journal DNS avec champs nommés |
| Total | 2 744 | Trois formats différents |

Les fichiers originaux sont conservés sans modification.

## 4. Méthode de prétraitement

Le script `scripts/pretraiter_logs.py` applique des expressions
régulières spécifiques à chaque journal.

### auth.log

Les catégories recherchées sont :

- Échecs d'authentification SSH.
- Connexions SSH réussies.
- Création de comptes.
- Modification de comptes.
- Modification de clés SSH.
- Modification de tâches CRON.

### access.log

Les catégories recherchées sont :

- Reconnaissance avec Gobuster.
- Utilisation de SQLmap.
- Tentatives d'injection SQL.
- Scripts PHP dans le répertoire uploads.
- Accès à `/etc/passwd`.

### dns.log

Les catégories recherchées sont :

- Requêtes vers `c2-demo.example.invalid`.
- Requêtes DNS de type TXT.

Une ligne peut correspondre à plusieurs catégories.

## 5. Conservation des preuves

Pour chaque événement sélectionné, le script conserve :

- Le nom du journal.
- Le numéro de ligne d'origine.
- La catégorie détectée.
- Le contenu original de la ligne.

Les résultats sont enregistrés au format JSON dans `resultats/`.

## 6. Première exécution

Commande utilisée :

```bash
python3 annexes/job02/scripts/pretraiter_logs.py
```

## 9. Version 2 : regroupement des échecs SSH

Une deuxième version du prétraitement a été développée. La version 1 a été conservée dans `scripts/pretraiter_logs_v1.py`.

La version 2 regroupe les échecs SSH par adresse IP au lieu de créer un événement distinct pour chaque tentative. Chaque groupe conserve le nombre de tentatives, les utilisateurs ciblés, les numéros de lignes et les contenus originaux.

Un seuil expérimental de 10 tentatives par adresse IP permet de signaler les volumes élevés. Ce seuil est adapté à la distribution observée dans les journaux étudiés ; il ne constitue pas une règle universelle.

### Résultats mesurés

| Journal | Version 1 | Version 2 |
|---|---:|---:|
| auth.log | 281 | 142 |
| access.log | 42 | 42 |
| dns.log | 94 | 94 |
| **Total** | **417** | **278** |

Le nombre d'événements produits diminue de 417 à 278, soit une réduction d'environ 33,3 %. Pour `auth.log`, la réduction est d'environ 49,5 %.

### Vérification du regroupement SSH

- 109 adresses IP regroupées.
- 248 tentatives SSH conservées au total.
- `203.0.113.99` : 58 tentatives.
- `198.51.100.200` : 20 tentatives.
- Les deux dernières adresses dépassent le seuil expérimental de 10 tentatives.

### Limites

Le regroupement est effectué sur l'ensemble du journal et non sur une fenêtre temporelle. Il ne permet donc pas de déterminer à lui seul si une attaque est en cours. Les contenus originaux sont conservés dans les groupes : la diminution du nombre d'événements ne signifie pas nécessairement une réduction équivalente du volume de données transmis au modèle.

## 10. Règle Fail2ban SSH

Un filtre personnalisé a été créé dans `regles/sshd-local.conf`.

Il détecte les échecs d'authentification SSH, y compris les tentatives visant des utilisateurs inexistants.

### Validation

Commande exécutée :

`fail2ban-regex annexes/donnees/logs/auth.log annexes/job02/regles/sshd-local.conf`

Résultats :
- 401 lignes analysées.
- 248 lignes reconnues par le filtre.
- 153 lignes non correspondantes.
- 0 ligne ignorée.
- Temps de traitement : 0,02 seconde.

Le filtre est validé sur le journal fourni. Ce test vérifie la reconnaissance des événements, mais ne démontre pas à lui seul le bannissement effectif d'une adresse IP par un service Fail2ban actif.


## 11. Règle Sigma SSH

Une règle Sigma a été créée dans `regles/ssh_failed_login.yml`.

Elle détecte les événements Linux du service SSH contenant `Failed password`. Elle est associée à la technique MITRE ATT&CK T1110 (Brute Force).

### Validation

Version utilisée : Sigma CLI 4.2.0.

Commande exécutée :

`sigma check annexes/job02/regles/ssh_failed_login.yml`

Résultats :
- 0 erreur.
- 0 erreur de condition.
- 0 anomalie de validation.

La règle passe le contrôle syntaxique et sémantique de Sigma. Ce contrôle ne constitue pas un test de détection sur un SIEM réel.


## 12. Règle Sigma Apache : tentatives d'injection SQL

Une deuxième règle Sigma a été créée dans `regles/apache_sqli.yml`.

Elle recherche plusieurs motifs suspects dans le journal Apache `access.log` :
- Les expressions `UNION SELECT`.
- Les références à `information_schema`.
- Les tentatives utilisant `SLEEP(5)`.
- Certaines formes d'injection booléenne.

### Validation de la règle

Commande exécutée :

`sigma check annexes/job02/regles/apache_sqli.yml`

Résultats :
- 0 erreur.
- 0 erreur de condition.
- 0 anomalie de validation.

### Test sur les événements Apache prétraités

Les 42 événements prétraités ont été convertis temporairement au format JSONL.
Le champ `contenu_original` a été transmis à Sigma sous le nom `message`.

Commande exécutée :

```bash
sigma match \
  --events /tmp/access_sqli_events.jsonl \
  --format jsonl \
  --product apache \
  --category webserver \
  annexes/job02/regles/apache_sqli.yml
```

Résultats :
- 42 événements examinés.
- 7 correspondances Sigma.
- 5 lignes sources distinctes : 714, 716, 717, 718 et 719.
- 2 correspondances supplémentaires dues au chevauchement des catégories `outil_sqlmap` et `tentative_sqli` aux lignes 717 et 718.

La tentative d'injection booléenne de la ligne 714 est détectée après correction du motif dans la règle.

Le test a affiché un avertissement concernant l'absence de champ d'horodatage dans les événements JSONL. La règle étant une détection simple et non une règle de corrélation temporelle, cet avertissement n'empêche pas les correspondances observées.

Cette détection identifie des motifs suspects. Elle ne prouve pas à elle seule qu'une injection SQL a réussi ni que des données ont été extraites.

### Vérification des faux positifs

Les 5 lignes sources correspondant aux 7 détections ont été examinées.
Elles contiennent toutes des motifs d'injection SQL associés à sqlmap.
Aucun faux positif n'a été identifié parmi ces correspondances.

Cette vérification porte uniquement sur les événements testés et ne garantit pas l'absence de faux positifs sur d'autres journaux.
