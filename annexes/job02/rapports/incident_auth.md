# Rapport d'incident – Authentification SSH

## 1. Résumé

Le journal `auth.log` contient une séquence d'événements suspects
sur le serveur `srv-web01`, le 20 octobre 2026.

Une adresse IP externe, `203.0.113.99`, est à l'origine de
58 échecs d'authentification SSH. Une connexion réussit ensuite
avec le compte `backup`. Ce compte exécute plusieurs commandes
privilégiées qui peuvent correspondre à une prise de contrôle
et à une tentative de maintien d'accès.

**Gravité estimée : élevée.**

## 2. Éléments observés

| Lignes | Observation |
|---|---|
| 75 à 80 | Échecs SSH pour plusieurs utilisateurs depuis `203.0.113.99`. |
| 81 | Connexion SSH réussie pour `backup` depuis cette même adresse. |
| 82 | Ouverture de session pour `backup` (UID 1005). |
| 83 à 84 | Création du compte `helpdesk` avec un répertoire personnel. |
| 85 | Ajout de `helpdesk` au groupe `sudo`. |
| 86 | Ajout de contenu au fichier `authorized_keys` de `helpdesk`. |
| 87 à 89 | Modification de la crontab du compte `backup`. |
| 90 | Fermeture de la session SSH de `backup`. |

## 3. Analyse

La succession des événements est préoccupante :

- Les échecs SSH peuvent correspondre à une phase de
  recherche ou de devinette d'identifiants.
- La connexion réussie de `backup` depuis la même adresse
  IP mérite une investigation.
- La création d'un compte supplémentaire et son ajout
  au groupe `sudo` peuvent permettre une élévation
  de privilèges et un accès supplémentaire.
- L'ajout d'une clé dans `authorized_keys` peut permettre
  une authentification SSH ultérieure.
- La modification de la crontab peut correspondre à une
  tentative de persistance.

Ces éléments constituent un faisceau d'indices sérieux.
Ils ne permettent toutefois pas de confirmer le contenu
de la clé ajoutée, la nature de la tâche planifiée ni
l'intention exacte de l'utilisateur.

## 4. Indicateurs à retenir

- Adresse IP source : `203.0.113.99`
- Compte utilisé lors de la connexion : `backup`
- Compte créé : `helpdesk`
- Fichier modifié : `/home/helpdesk/.ssh/authorized_keys`
- Mécanisme à examiner : crontab de `backup`

## 5. Faux positifs et limites

Une connexion SSH réussie ou une modification de crontab
ne constitue pas isolément une preuve d'attaque.

L'analyse repose ici sur la corrélation des événements
et leur proximité chronologique.

Les adresses IP de ce jeu de données sont fictives.
Il s'agit d'un exercice sur des journaux synthétiques.

## 6. Actions recommandées

1. Vérifier la légitimité de la connexion du compte `backup`.
2. Examiner les clés SSH autorisées de `backup` et `helpdesk`.
3. Vérifier les groupes et privilèges du compte `helpdesk`.
4. Examiner le contenu de la crontab de `backup`.
5. Si l'incident est confirmé, isoler le serveur et révoquer
   les accès compromis selon la procédure de réponse à incident.
6. Préserver les journaux et les éléments utiles à l'investigation.

## 7. Conclusion

Les événements observés sont compatibles avec une compromission
du compte `backup`, suivie d'une création de compte privilégié
et de mécanismes potentiels de persistance.

Une investigation complémentaire est nécessaire pour confirmer
la compromission et déterminer son étendue.

**Source :** `annexes/job01/logs_numerotes/auth.log`,
lignes 75 à 90.
