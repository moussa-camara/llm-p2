import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from llm_client import ask_detail

BASE = Path(__file__).resolve().parents[1]
ENTREES = BASE / "resultats"
SORTIES = BASE / "resultats" / "analyse_pretraite"

PROMPT_SYSTEME = """
Tu es un analyste SOC spécialisé dans l'analyse de journaux de sécurité.

Tu reçois des événements JSON issus d'un prétraitement déterministe.
Analyse uniquement les événements transmis et leurs contenus originaux.

Réponds exclusivement avec un objet JSON valide, sans Markdown.

Schéma obligatoire :
{
  "incidents": [
    {
      "description": "description factuelle",
      "gravite": "faible|moyenne|elevee|critique",
      "lignes": [1]
    }
  ],
  "iocs": [
    {
      "type": "ip|domaine|compte|fichier|url|autre",
      "valeur": "valeur exacte",
      "lignes": [1],
      "contexte": "justification"
    }
  ],
  "activites_legitimes": [
    {
      "description": "description",
      "indicateurs": ["valeur"],
      "lignes": [1]
    }
  ],
  "incertitudes": []
}

Contraintes :
- Utilise uniquement les numéros de lignes d'origine présents dans les événements.
- N'invente aucune valeur, aucun événement ni aucun numéro de ligne.
- Distingue une tentative d'attaque d'une compromission confirmée.
- Ne classe pas automatiquement une activité inhabituelle comme malveillante.
- Signale les informations manquantes et les incertitudes dues au prétraitement.
- Ne conclus pas au succès d'une attaque sans preuve.
- Ne considère pas chaque adresse IP ayant provoqué un échec SSH comme un IoC confirmé.
- Distingue les adresses simplement observées des adresses associées à un comportement malveillant suffisamment étayé.
- Précise lorsque les événements disponibles ne permettent pas de reconstituer toute la chronologie.
"""


def analyser(nom, donnees, profil):
    evenements = donnees["evenements"]
    contenu = json.dumps(evenements, ensure_ascii=False)

    messages = [
        {"role": "system", "content": PROMPT_SYSTEME},
        {
            "role": "user",
            "content": (
                f"Journal : {nom}\n"
                f"Nombre d'événements prétraités : {len(evenements)}\n\n"
                "Analyse les événements JSON suivants :\n"
                f"{contenu}"
            )
        }
    ]

    resultat = ask_detail(
        messages,
        temperature=0.0,
        timeout=180,
        max_retries=2,
        profil=profil
    )

    texte = resultat["texte"]

    try:
        json.loads(texte)
        json_valide = True
    except json.JSONDecodeError:
        json_valide = False

    return {
        "journal": nom,
        "methode": "pretraitement_deterministe",
        "nombre_evenements": len(evenements),
        "taille_entree_octets": len(contenu.encode("utf-8")),
        "modele": resultat.get("modele"),
        "reponse": texte,
        "json_valide": json_valide,
        "latence_s": round(resultat["latence_s"], 3),
        "usage": resultat.get("usage", {})
    }


def main():
    parser = argparse.ArgumentParser(
        description="Analyse LLM des journaux prétraités de Job02."
    )
    parser.add_argument("--profil", choices=["A", "B"], default="A")
    parser.add_argument(
        "--journal",
        choices=["auth.log", "access.log", "dns.log"]
    )
    args = parser.parse_args()

    profil = "" if args.profil == "A" else "B"
    SORTIES.mkdir(parents=True, exist_ok=True)

    journaux = [args.journal] if args.journal else [
        "auth.log", "access.log", "dns.log"
    ]

    for nom in journaux:
        chemin = ENTREES / f"{nom}.pretraite.json"

        if not chemin.is_file():
            print(f"Fichier introuvable : {chemin}", file=sys.stderr)
            continue

        donnees = json.loads(chemin.read_text(encoding="utf-8"))

        if not isinstance(donnees.get("evenements"), list):
            print(f"Format JSON inattendu : {chemin}", file=sys.stderr)
            continue

        print(
            f"\nJournal : {nom} | "
            f"{len(donnees['evenements'])} événements",
            flush=True
        )

        try:
            resultat = analyser(nom, donnees, profil)
            destination = SORTIES / f"{nom}_{args.profil}.json"

            destination.write_text(
                json.dumps(resultat, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8"
            )

            print(f"JSON valide : {resultat['json_valide']}")
            print(f"Modèle : {resultat['modele']}")
            print(f"Latence : {resultat['latence_s']} s")
            print(f"Usage : {resultat['usage']}")
            print(f"Résultat : {destination}")

        except Exception as erreur:
            print(f"Erreur sur {nom} : {erreur}", file=sys.stderr)


if __name__ == "__main__":
    main()
