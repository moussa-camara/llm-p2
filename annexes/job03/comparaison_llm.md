# Comparaison des outils d'analyse — Job03

## 1. Référence

L'audit manuel de `api_notes_original.py` a identifié 11 vulnérabilités
(V01 à V11), consignées dans `reference_audit.md`.

Cette référence sert de base à la comparaison.

## 2. Résultats Gemini

Modèle : gemini-2.5-flash
Température : 0.0
Latence : 3,14 secondes
Tokens : 2 142
Format retourné : JSON valide
Vulnérabilités identifiées : 7

Les sept vulnérabilités correspondent à des éléments de la référence :
- jeton d'authentification falsifiable ;
- injection SQL ;
- SSRF ;
- désérialisation YAML non sécurisée ;
- injection de commande système ;
- redirection ouverte ;
- mode debug activé.

Aucun faux positif au niveau des vulnérabilités n'a été constaté.

Limite importante : les numéros de ligne annoncés par Gemini sont incorrects
pour plusieurs détections. Les vulnérabilités sont identifiées, mais leur
localisation doit être vérifiée manuellement.

## 3. Résultats Bandit

Version : Bandit 1.6.2

Le scan initial a détecté quatre vulnérabilités :
- B506 : YAML non sécurisé ;
- B605 : exécution de commande avec shell ;
- B311 : générateur pseudo-aléatoire ;
- B201 : Flask debug activé.

Comparaison à la référence :
- Vrais positifs : 4
- Faux positifs : 0
- Faux négatifs : 7
- Précision : 100 %
- Rappel : 36,36 %

## 4. Mesures comparatives

| Indicateur | Gemini | Bandit |
|---|---:|---:|
| Vrais positifs | 7 | 4 |
| Faux positifs | 0 | 0 |
| Faux négatifs | 4 | 7 |
| Précision | 100 % | 100 % |
| Rappel | 63,64 % | 36,36 % |
| Latence mesurée | 3,14 s | Non mesurée |
| Format structuré | JSON valide | JSON disponible |
| Localisation exacte | Plusieurs erreurs | Lignes signalées par l'outil |

Les métriques sont calculées par correspondance au niveau des vulnérabilités
et non par correspondance exacte des numéros de ligne.

## 5. Analyse

Gemini détecte davantage de vulnérabilités que Bandit dans cet essai.
Il identifie notamment les jetons falsifiables, la SSRF, l'injection SQL
et la redirection ouverte.

Bandit détecte automatiquement quatre problèmes correspondant à des
motifs de code connus. Il est rapide et reproductible, mais son rappel
est limité sur cet exemple.

Gemini fournit une analyse plus large, mais peut se tromper sur les lignes
et nécessite une validation humaine. Une détection par le modèle ne constitue
pas à elle seule une preuve d'exploitabilité.

## 6. Conclusion

Les deux approches sont complémentaires :
- Bandit apporte une analyse statique reproductible ;
- Gemini apporte une revue plus large et des propositions de correction ;
- l'audit manuel et les tests restent nécessaires pour confirmer les résultats.

La combinaison des outils avec une validation humaine est préférable
à l'utilisation isolée d'un seul outil.

Les résultats correspondent à un seul essai Gemini et ne mesurent pas
la variabilité entre plusieurs exécutions.
