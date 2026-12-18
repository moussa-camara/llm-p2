# Spécification du prompt d'extraction des IoC

## 1. Objectif
Analyser un journal de sécurité afin d'identifier les indicateurs de compromission (IoC), les événements suspects et les activités légitimes, sans inventer d'informations.

## 2. Entrées
- Nom du journal : auth.log, access.log ou dns.log.
- Contenu du journal : lignes originales, avec leurs numéros si disponibles.
- Contexte : analyse de sécurité informatique.

## 3. Format JSON attendu

{
  "journal": "nom_du_journal",
  "incidents": [
    {
      "description": "description factuelle",
      "gravite": "faible|moyenne|elevee|critique",
      "lignes": [1, 2]
    }
  ],
  "iocs": [
    {
      "type": "ip|domaine|compte|fichier|url|autre",
      "valeur": "indicateur exact",
      "lignes": [1, 2],
      "contexte": "justification"
    }
  ],
  "activites_legitimes": [
    {
      "description": "activité identifiée",
      "indicateurs": ["valeur"],
      "lignes": [1]
    }
  ],
  "incertitudes": []
}

## 4. Contraintes
- Répondre uniquement avec un objet JSON valide.
- Ne jamais inventer un IoC, un compte, une adresse ou un numéro de ligne.
- Reprendre exactement les valeurs présentes dans le journal.
- Distinguer une tentative d'attaque d'une compromission confirmée.
- Ne pas considérer automatiquement une activité inhabituelle comme malveillante.
- Signaler les informations impossibles à confirmer dans les incertitudes.
- Ne pas confondre les activités légitimes avec les incidents.

## 5. Critères de réussite
- JSON valide et conforme au schéma.
- IoC présents dans le journal source.
- Numéros de ligne exacts.
- Détection des événements suspects de la vérité terrain.
- Absence de faux positifs sur les activités légitimes.
- Conclusions proportionnées aux preuves disponibles.
