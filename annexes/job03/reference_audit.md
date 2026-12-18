# Référence manuelle – Audit de sécurité Job03

## Méthode

Analyse manuelle de `api_notes.py` avant l'exécution de Bandit
et de l'analyse par LLM.

Les gravités sont des estimations pour le contexte du TP.
Les numéros correspondent aux lignes du fichier initial.

## Vulnérabilités identifiées

| ID | Lignes | Vulnérabilité | CWE | Gravité |
|---|---:|---|---|---|
| V01 | 15 | Secret codé en dur | CWE-798 | Moyenne |
| V02 | 23-29 | Jeton Base64 non signé : rôle modifiable et absence de vérification d'intégrité | CWE-345 | Critique |
| V03 | 44-46 | Absence de contrôle du propriétaire de la note (IDOR) | CWE-639 | Élevée |
| V04 | 52 | Injection SQL par concaténation du paramètre `term` | CWE-89 | Critique |
| V05 | 58-61 | Modification de champs sensibles du profil par mise à jour non filtrée | CWE-915 | Élevée |
| V06 | 64-67 | SSRF : URL contrôlée par l'utilisateur transmise à `requests.get` | CWE-918 | Élevée |
| V07 | 70-73 | Désérialisation YAML non sûre avec `yaml.Loader` | CWE-502 | Critique |
| V08 | 76-80 | Injection de commandes système via `os.system` et paramètre `name` | CWE-78 | Critique |
| V09 | 83-86 | Jeton de réinitialisation généré avec `random.randint` | CWE-330 | Moyenne |
| V10 | 89-91 | Redirection externe non contrôlée | CWE-601 | Moyenne |
| V11 | 102-103 | Mode debug activé et serveur accessible sur toutes les interfaces | CWE-489 | Élevée |

## Justification des principaux constats

### V01 – Secret codé en dur
La valeur `SECRET_KEY` est directement présente dans le code.
Elle n'est pas utilisée dans le mécanisme de jeton actuel,
mais sa présence constitue une mauvaise pratique de gestion
des secrets.

### V02 – Jeton falsifiable
Le jeton est uniquement encodé en Base64.
Il n'est ni signé ni vérifié cryptographiquement.
Un utilisateur peut modifier le rôle contenu dans le jeton,
puis transmettre ce jeton dans l'en-tête Authorization.

### V03 – Contrôle d'accès insuffisant
La route `/notes/<note_id>` récupère une note par son identifiant
sans vérifier que l'utilisateur authentifié en est propriétaire.

### V04 – Injection SQL
Le paramètre `q` est directement concaténé dans la requête SQL
avec une f-string au lieu d'utiliser un paramètre SQL.

### V05 – Modification de profil non filtrée
La méthode `profile.update()` accepte les champs transmis
par le client, y compris `name` et `role`.

### V06 – SSRF
La route `/preview` transmet directement l'URL fournie
par le client à `requests.get`, sans restriction de destination.

### V07 – Désérialisation YAML non sûre
La fonction `yaml.load` utilise `yaml.Loader` sur des données
envoyées par le client. Ce chargement peut permettre
l'exécution de comportements dangereux.

### V08 – Injection de commandes
Le paramètre `name` est concaténé dans une commande système
exécutée avec `os.system`.

### V09 – Génération aléatoire insuffisante
`random.randint` n'est pas adapté à la génération de jetons
de sécurité imprévisibles.

### V10 – Redirection non contrôlée
La destination de `redirect` est directement contrôlée
par le paramètre `next`, ce qui peut permettre une redirection
vers un site externe.

### V11 – Mode debug
L'application démarre avec `debug=True` et écoute sur `0.0.0.0`.
Ce paramétrage ne doit pas être utilisé en production.

## Limites

Cette référence est une analyse manuelle initiale.
Les outils automatisés peuvent détecter une partie seulement
des vulnérabilités. Une absence d'alerte ne prouve pas
l'absence de vulnérabilité.

Le fichier `init_db.py` contient des identifiants fictifs
en clair, prévus pour les tests du TP. Ils ne doivent pas
être réutilisés dans un environnement réel.
