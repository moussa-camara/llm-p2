# Comparaison des journaux bruts et prétraités

## Résultats mesurés

| Journal | Brut (tokens) | Prétraité (tokens) | Évolution |
|---|---:|---:|---:|
| auth.log | 30 038 | 30 210 | +0,6 % |
| access.log | 177 048 | 6 292 | -96,4 % |
| dns.log | 58 366 | 11 953 | -79,5 % |
| **Total** | **265 452** | **48 455** | **-81,7 %** |

## Analyse

Le prétraitement réduit la consommation totale de tokens de 81,7 % sur les trois journaux.

La réduction est particulièrement importante pour access.log et dns.log.
Pour auth.log, la consommation augmente légèrement de 0,6 %.

## Limites

Cette comparaison est indicative : les prompts et le découpage en lots diffèrent entre les exécutions brutes et prétraitées. Les résultats ne proviennent donc pas d'un protocole strictement identique.

Une seule exécution prétraitée a été mesurée. Ces résultats ne suffisent pas à établir une performance moyenne.

