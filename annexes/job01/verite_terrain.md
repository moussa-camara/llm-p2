# Vérité terrain – Analyse des journaux

Date des événements : 20/10/2026

## 1. auth.log – Authentification

### Activité suspecte
- 248 tentatives de connexion SSH échouées.
- 58 échecs associés à l'adresse 203.0.113.99.
- 12 échecs SSH supplémentaires proviennent de 198.51.100.200, sans connexion réussie démontrée.
- Le compte backup subit plusieurs échecs depuis 203.0.113.99, puis une connexion par mot de passe réussit à 02:33:02.
- Le compte backup crée ensuite l'utilisateur helpdesk, l'ajoute au groupe sudo et modifie son fichier authorized_keys.
- Une modification de crontab est également observée pour backup à 02:37.

Conclusion : forte suspicion de compromission du compte backup, suivie d'une tentative de persistance et d'élévation de privilèges. Le contenu de la crontab n'étant pas disponible, son usage malveillant reste à confirmer.

### Activité probablement légitime
- Connexions par clé publique des comptes alice, bob, carol et dave.
- Commandes d'administration courantes : mises à jour de paquets, consultation de journaux et vérification du service nginx.
- Sessions CRON régulières de root.

## 2. access.log – Requêtes web

### Activité suspecte
- Reconnaissance de répertoires avec Gobuster depuis 198.51.100.130.
- Tentatives d'injection SQL avec sqlmap sur products.php.
- Tentative d'injection SQL temporelle avec SLEEP(5).
- Requêtes vers un fichier PHP dans uploads avec des paramètres de commande.
- Tentatives de lecture de /etc/passwd et d'exécution de commandes système.

Conclusion : scénario probable d'attaque web comprenant reconnaissance, tentatives d'injection SQL et utilisation possible d'un webshell PHP. Les codes HTTP 200 ne prouvent pas à eux seuls que les attaques ont réussi.

## 3. dns.log – Activité DNS

### Activité probablement légitime
- Requêtes TXT régulières vers _dmarc.example.org et selector1._domainkey.example.org depuis 10.0.0.30.
- Ces requêtes sont compatibles avec des vérifications de configuration e-mail DMARC et DKIM.

### Activité suspecte
- À partir de 16:40, le client 10.0.0.47 effectue des requêtes TXT rapprochées vers des sous-domaines longs et apparemment aléatoires de c2-demo.example.invalid.
- La répétition et la forme des noms interrogés sont compatibles avec un possible tunnel DNS ou une communication de commande et contrôle.

Conclusion : activité DNS fortement suspecte sur 10.0.0.47. Une exfiltration ou une communication C2 réussie ne peut pas être confirmée avec ces seules lignes.

## 4. Synthèse générale

Trois ensembles d'événements suspects sont identifiés :
1. Compromission probable du compte backup et actions de persistance dans auth.log.
2. Tentatives d'exploitation web et possible webshell dans access.log.
3. Communication DNS suspecte depuis 10.0.0.47 dans dns.log.

Ces éléments constituent la référence initiale pour évaluer la capacité des modèles à détecter les incidents sans confondre les activités légitimes avec les activités suspectes.
