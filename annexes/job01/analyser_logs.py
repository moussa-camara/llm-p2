import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from llm_client import ask_detail

BASE = Path(__file__).resolve().parent
LOGS = BASE / "logs_numerotes"
SORTIES = BASE / "resultats" / "analyse_logs"

PROMPT_SYSTEME = """
Tu es un analyste SOC spécialisé dans l'analyse de journaux.
Analyse uniquement les lignes reçues.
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
- Conserve les numéros de ligne fournis.
- N'invente aucune valeur ni aucun numéro de ligne.
- Distingue une tentative d'attaque d'une compromission confirmée.
- Ne classe pas automatiquement une activité inhabituelle comme malveillante.
- Signale les incertitudes.
- Ne conclus pas au succès d'une attaque sans preuve.
- Ne considère pas chaque adresse IP ayant provoqué un échec SSH comme un IoC confirmé.
- Une tentative échouée isolée doit être décrite comme une activité suspecte, pas comme une compromission.
- Distingue les adresses simplement observées des adresses associées à un comportement malveillant suffisamment étayé.
- Ne présente pas une adresse IP comme IoC confirmé uniquement parce qu'elle apparaît dans le journal.
- Privilégie les indicateurs liés à plusieurs événements cohérents et à des actions post-authentification suspectes.
"""


def analyser_lot(nom, lignes, debut, profil, modele):
    contenu = "\n".join(lignes)

    messages = [
        {"role": "system", "content": PROMPT_SYSTEME},
        {
            "role": "user",
            "content": (
                f"Journal : {nom}\n"
                f"Lot : lignes {debut} à {debut + len(lignes) - 1}\n\n"
                f"Analyse ces lignes :\n{contenu}"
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
        "debut_ligne": debut,
        "fin_ligne": debut + len(lignes) - 1,
        "modele": resultat.get("modele", modele),
        "reponse": texte,
        "json_valide": json_valide,
        "latence_s": round(resultat["latence_s"], 3),
        "usage": resultat.get("usage", {})
    }


def main():
    parser = argparse.ArgumentParser(
        description="Analyse des journaux de sécurité par LLM."
    )
    parser.add_argument("--profil", choices=["A", "B"], default="A")
    parser.add_argument("--journal", choices=["auth.log", "access.log", "dns.log"])
    parser.add_argument("--taille-lot", type=int, default=100)
    parser.add_argument("--suffixe", default="", help="Suffixe ajouté aux fichiers de résultats.")
    args = parser.parse_args()

    if args.taille_lot < 1:
        parser.error("--taille-lot doit être supérieur à zéro")

    profil = "" if args.profil == "A" else "B"
    SORTIES.mkdir(parents=True, exist_ok=True)

    journaux = [args.journal] if args.journal else [
        "auth.log", "access.log", "dns.log"
    ]

    for nom in journaux:
        chemin = LOGS / nom
        if not chemin.is_file():
            print(f"Journal introuvable : {chemin}", file=sys.stderr)
            continue

        lignes = chemin.read_text(encoding="utf-8").splitlines()
        resultats = []
        print(f"\nAnalyse de {nom} : {len(lignes)} lignes")

        for index in range(0, len(lignes), args.taille_lot):
            lot = lignes[index:index + args.taille_lot]
            debut = index + 1
            print(
                f"Lot {debut}-{debut + len(lot) - 1}",
                flush=True
            )
            try:
                resultat = analyser_lot(
                    nom, lot, debut, profil,
                    "Gemini" if args.profil == "A" else "Mistral"
                )
                resultats.append(resultat)
                print(
                    f"JSON valide : {resultat['json_valide']} | "
                    f"latence : {resultat['latence_s']} s"
                )
            except Exception as erreur:
                resultats.append({
                    "journal": nom,
                    "debut_ligne": debut,
                    "fin_ligne": debut + len(lot) - 1,
                    "erreur": str(erreur)
                })
                print(f"Erreur sur le lot : {erreur}", file=sys.stderr)

        suffixe = f"_{args.suffixe}" if args.suffixe else ""
        destination = SORTIES / f"{nom}_{args.profil}{suffixe}.json"
        destination.write_text(
            json.dumps(resultats, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8"
        )
        print(f"Résultats enregistrés : {destination}")


if __name__ == "__main__":
    main()
