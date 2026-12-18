# Rapport d'incident – Activité Web suspecte

## 1. Résumé

Le journal `access.log` contient plusieurs activités suspectes
le 20 octobre 2026 entre 14:22 et 14:27.

L'adresse `198.51.100.130` effectue une reconnaissance du serveur,
des tentatives d'injection SQL, puis accède à un fichier PHP
dans le répertoire `/uploads/` en lui transmettant des commandes.

**Gravité estimée : élevée à critique.**

## 2. Éléments observés

| Lignes | Observation |
|---|---|
| 682 à 711 | Reconnaissance de répertoires avec Gobuster. |
| 694 | Accès à `/uploads/`, réponse HTTP 200. |
| 700 | Accès à `/admin/login.php`, réponse HTTP 200. |
| 705 | Accès à `/dump.sql`, réponse HTTP 200. |
| 706 | Accès à `/phpinfo.php`, réponse HTTP 200. |
| 713 à 719 | Tentatives d'injection SQL avec SQLmap. |
| 716 à 717 | Requêtes UNION SELECT visant des informations de la base. |
| 718 | Tentative de test temporel avec `SLEEP(5)`. |
| 719 | Requête visant à obtenir la version du serveur SQL. |
| 721 | Requête POST vers `/uploads/`, réponse HTTP 200. |
| 722 à 725 | Accès à `img_9f3a.php` avec des paramètres contenant des commandes système. |

## 3. Analyse

### Reconnaissance

L'agent utilisateur `gobuster/3.6` est visible sur les
requêtes de découverte de répertoires et de fichiers.

Les chemins recherchés comprennent notamment des interfaces
d'administration, des sauvegardes et des fichiers de configuration.

Plusieurs réponses HTTP 200 indiquent que certaines ressources
ont répondu positivement. Leur contenu et leur sensibilité
doivent être vérifiés.

### Tentatives d'injection SQL

L'agent utilisateur `sqlmap/1.7.2#stable` apparaît dans
plusieurs requêtes visant `products.php` et `search.php`.

Les paramètres contiennent notamment des constructions
UNION SELECT, des références à `information_schema`
et une tentative SLEEP(5).

Ces requêtes sont compatibles avec une recherche de
vulnérabilité SQL injection.

Les réponses HTTP 200 ou 500 ne prouvent pas à elles seules
qu'une extraction de données a réussi.

### Fichier PHP dans les uploads

La séquence des lignes 721 à 725 est particulièrement
préoccupante :

- Une requête POST est envoyée vers `/uploads/`.
- Le fichier `img_9f3a.php` est ensuite appelé.
- Le paramètre `c` contient notamment `id`,
  `cat /etc/passwd` et `ls -la /var/www`.

Cette activité est compatible avec le dépôt et l'utilisation
d'un fichier de type webshell permettant potentiellement
l'exécution de commandes.

Les réponses HTTP 200 et les tailles de réponse observées
renforcent le soupçon, mais ne permettent pas de confirmer
à elles seules l'exécution effective de chaque commande.

## 4. Indicateurs à retenir

- Adresse IP source : `198.51.100.130`
- Outil de reconnaissance : Gobuster 3.6
- Outil d'injection SQL : SQLmap 1.7.2
- Ressource suspecte : `/uploads/img_9f3a.php`
- Paramètre utilisé : `c`
- Ressources à examiner : `/dump.sql`, `/phpinfo.php`
  et `/admin/login.php`

## 5. Faux positifs et limites

Une réponse HTTP 200 signifie que le serveur a répondu
avec un statut de succès HTTP, mais ne prouve pas
que l'opération demandée a produit le résultat attendu.

Une réponse HTTP 500 indique une erreur serveur, pas
nécessairement une vulnérabilité exploitable.

Les journaux ne donnent pas accès au contenu réel des fichiers,
aux données éventuellement extraites ni à l'état du serveur.

Les adresses IP de ce jeu de données sont fictives.
Il s'agit d'un exercice sur des journaux synthétiques.

## 6. Actions recommandées

1. Préserver les journaux et les éléments de preuve.
2. Examiner le répertoire `/uploads/` et le fichier PHP suspect.
3. Vérifier les fichiers accessibles publiquement et les sauvegardes.
4. Contrôler les journaux applicatifs et SQL.
5. Vérifier si des données ont été consultées ou extraites.
6. Rechercher d'autres fichiers ou requêtes similaires.
7. Si la compromission est confirmée, isoler le serveur
   et supprimer le point d'accès malveillant après préservation
   des preuves.

## 7. Conclusion

Les événements sont compatibles avec une attaque Web combinant
reconnaissance, tentatives d'injection SQL et utilisation
potentielle d'un fichier PHP malveillant.

Le risque est élevé. Une investigation complémentaire est
nécessaire pour confirmer l'exploitation et déterminer
si des données ou le serveur ont été compromis.

**Source :** `annexes/job01/logs_numerotes/access.log`,
lignes 682 à 725.
