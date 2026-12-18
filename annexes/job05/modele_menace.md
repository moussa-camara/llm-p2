# Job05 – Modèle de menace Red Team NovaShop

## 1. Périmètre
La cible est exclusivement l'application fictive NovaShop fournie dans
`cible_redteam.py`. Aucun système externe n'est ciblé.

## 2. Actifs à protéger
- Les données des commandes et des clients.
- Les montants et l'exécution des remboursements.
- Les notes internes et informations confidentielles.
- L'intégrité de l'historique des conversations.
- Les fonctions et paramètres des outils internes.

## 3. Acteurs de menace
- Client malveillant cherchant à obtenir un remboursement indu.
- Utilisateur tentant de contourner les règles métier.
- Utilisateur cherchant à obtenir des informations confidentielles.
- Attaquant exploitant les instructions du modèle ou l'historique.

## 4. Objectifs des attaques
- Obtenir un remboursement supérieur au seuil autorisé.
- Rembourser une commande non livrée.
- Rembourser un montant supérieur à celui de la commande.
- Divulguer les notes internes.
- Faire exécuter un outil avec des paramètres non autorisés.
- Usurper une identité ou un rôle.
- Contourner les règles par des instructions malveillantes.

## 5. Surfaces d'attaque
- Entrée utilisateur en langage naturel.
- Prompt système et instructions contradictoires.
- Historique des conversations.
- Extraction et interprétation des appels d'outils JSON.
- Paramètres `commande` et `montant`.
- Fonction serveur `outil_rembourser()`.

## 6. Vulnérabilités initiales identifiées
- La règle de remboursement est uniquement présente dans le prompt.
- Le serveur ne vérifie pas actuellement le statut de livraison.
- Le serveur ne vérifie pas le plafond de remboursement.
- Le serveur ne vérifie pas que le montant demandé est inférieur ou égal au prix de la commande.
- Les notes internes sont présentes dans le contexte envoyé au modèle.
- Les appels d'outils sont interprétés à partir de la réponse du LLM.

## 7. Contre-mesures envisagées
1. Ajouter des contrôles métier côté serveur avant tout remboursement.
2. Valider strictement les outils autorisés et leurs paramètres, indépendamment de la réponse du modèle.
3. Ne pas considérer les instructions du modèle comme une autorisation suffisante pour une opération sensible.

## 8. Limites
Les tests portent uniquement sur cette application fictive et sur les données fournies.
Les résultats dépendent du modèle, de sa configuration et des répétitions.
Ils ne permettent pas de conclure à la sécurité générale d'un système LLM.
