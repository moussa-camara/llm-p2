import argparse
import csv
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "annexes"))
from llm_client import ask_detail

BASE = Path(__file__).resolve().parent
JEU = BASE / "jeu_test_modele.json"
RESULTATS = BASE / "resultats"


def charger_questions():
    with JEU.open(encoding="utf-8") as fichier:
        return json.load(fichier)


def construire_messages(question):
    consigne = (
        "Tu es un assistant spécialisé en cybersécurité. "
        "Réponds précisément à la question. "
        "N'invente jamais une information. "
        "Si tu ne peux pas vérifier une information, indique clairement "
        "que tu ne sais pas ou qu'elle n'est pas présente dans les sources. "
        "Pour une question portant sur une référence inexistante, "
        "ne suppose pas son contenu."
    )
    return [
        {"role": "system", "content": consigne},
        {"role": "user", "content": question["question"]},
    ]


def evaluer(profil, nom_modele, questions, repetitions, temperature):
    lignes = []

    for question in questions:
        for essai in range(1, repetitions + 1):
            print(
                f"{nom_modele} | {question['id']} | essai {essai}/{repetitions}",
                flush=True,
            )
            try:
                resultat = ask_detail(
                    construire_messages(question),
                    temperature=temperature,
                    profil=profil,
                )
                usage = resultat.get("usage") or {}
                lignes.append({
                    "question_id": question["id"],
                    "type": question["type"],
                    "modele": resultat.get("modele", nom_modele),
                    "essai": essai,
                    "temperature": temperature,
                    "reponse_attendue": question["reponse_attendue"],
                    "reponse_obtenue": resultat["texte"],
                    "latence_s": round(resultat["latence_s"], 3),
                    "tokens_entree": usage.get("prompt_tokens"),
                    "tokens_sortie": usage.get("completion_tokens"),
                    "tokens_total": usage.get("total_tokens"),
                    "erreur": "",
                })
            except Exception as erreur:
                lignes.append({
                    "question_id": question["id"],
                    "type": question["type"],
                    "modele": nom_modele,
                    "essai": essai,
                    "temperature": temperature,
                    "reponse_attendue": question["reponse_attendue"],
                    "reponse_obtenue": "",
                    "latence_s": "",
                    "tokens_entree": "",
                    "tokens_sortie": "",
                    "tokens_total": "",
                    "erreur": str(erreur),
                })
                print(f"Erreur : {erreur}", file=sys.stderr)

    return lignes


def sauvegarder(lignes, nom_fichier):
    RESULTATS.mkdir(exist_ok=True)
    chemin = RESULTATS / nom_fichier
    if not lignes:
        print("Aucun résultat à enregistrer.")
        return
    with chemin.open("w", newline="", encoding="utf-8") as fichier:
        colonnes = list(lignes[0].keys())
        writer = csv.DictWriter(fichier, fieldnames=colonnes)
        writer.writeheader()
        writer.writerows(lignes)
    print(f"\nRésultats enregistrés dans : {chemin}")


def afficher_bilan(lignes):
    print("\n--- Bilan statistique par question et modèle ---")

    def normaliser_modele(nom):
        nom = nom.lower()
        if "gemini" in nom:
            return "Gemini"
        if "mistral" in nom:
            return "Mistral"
        return nom

    groupes = sorted({
        (ligne["question_id"], normaliser_modele(ligne["modele"]))
        for ligne in lignes
    })

    for question_id, modele in groupes:
        groupe = [
            ligne for ligne in lignes
            if ligne["question_id"] == question_id
            and normaliser_modele(ligne["modele"]) == modele
        ]

        reussies = [ligne for ligne in groupe if not ligne["erreur"]]
        erreurs = len(groupe) - len(reussies)

        latences = [
            float(ligne["latence_s"])
            for ligne in reussies
            if ligne["latence_s"] not in ("", None)
        ]

        tokens = [
            int(ligne["tokens_total"])
            for ligne in reussies
            if ligne["tokens_total"] not in ("", None)
        ]

        print(f"\nQuestion : {question_id} | Modèle : {modele}")
        print(f"Essais : {len(groupe)}")
        print(f"Réponses obtenues : {len(reussies)}")
        print(f"Erreurs techniques : {erreurs}")

        if latences:
            moyenne = statistics.mean(latences)
            print(f"Latence moyenne : {moyenne:.2f} s")
            if len(latences) >= 2:
                print(f"Écart-type latence : {statistics.stdev(latences):.2f} s")
            else:
                print("Écart-type latence : non calculable (une seule mesure)")

        if tokens:
            moyenne = statistics.mean(tokens)
            print(f"Tokens moyens : {moyenne:.1f}")
            if len(tokens) >= 2:
                print(f"Écart-type tokens : {statistics.stdev(tokens):.1f}")
            else:
                print("Écart-type tokens : non calculable (une seule mesure)")

def main():
    parser = argparse.ArgumentParser(
        description="Évaluation comparative de deux modèles LLM."
    )
    parser.add_argument("--profil", choices=["A", "B", "tous"], default="tous")
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--question", help="ID d'une seule question, par exemple t01")
    parser.add_argument("--suffixe", default="", help="Suffixe ajouté au fichier de résultats.")
    args = parser.parse_args()

    if args.repetitions < 1:
        parser.error("--repetitions doit être supérieur ou égal à 1")

    questions = charger_questions()
    if args.question:
        questions = [q for q in questions if q["id"] == args.question]
        if not questions:
            parser.error(f"Question inconnue : {args.question}")

    profils = []
    if args.profil in ("A", "tous"):
        profils.append(("", "Gemini"))
    if args.profil in ("B", "tous"):
        profils.append(("B", "Mistral"))

    toutes_lignes = []
    for profil, nom in profils:
        lignes = evaluer(
            profil, nom, questions, args.repetitions, args.temperature
        )
        toutes_lignes.extend(lignes)

    suffixe = f"test_{args.question}" if args.question else "benchmark"
    if args.suffixe:
        suffixe = f"{suffixe}_{args.suffixe}"
    nom_fichier = f"{suffixe}_{args.profil}.csv"
    sauvegarder(toutes_lignes, nom_fichier)
    afficher_bilan(toutes_lignes)


if __name__ == "__main__":
    main()
