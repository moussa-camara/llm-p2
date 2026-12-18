#!/usr/bin/env python3

import json
import re
from pathlib import Path
from datetime import datetime

# Chemins du projet
BASE_DIR = Path(__file__).resolve().parents[2]
DOSSIER_LOGS = BASE_DIR / "donnees" / "logs"
DOSSIER_RESULTATS = BASE_DIR / "job02" / "resultats"

# Motifs de détection par type de journal
REGLES = {
    "auth.log": [
        ("echec_ssh", re.compile(r"Failed password", re.I)),
        ("connexion_ssh_reussie", re.compile(r"Accepted (password|publickey)", re.I)),
        ("creation_compte", re.compile(r"useradd", re.I)),
        ("modification_compte", re.compile(r"usermod", re.I)),
        ("modification_cles_ssh", re.compile(r"authorized_keys", re.I)),
        ("modification_cron", re.compile(r"CRON.*(REPLACE|CMD)", re.I)),
    ],
    "access.log": [
        ("reconnaissance_gobuster", re.compile(r"gobuster", re.I)),
        ("outil_sqlmap", re.compile(r"sqlmap", re.I)),
        ("tentative_sqli", re.compile(r"SLEEP\s*\(|UNION\s+SELECT|information_schema", re.I)),
        ("script_php_uploads", re.compile(r"/uploads/[^ ?]*\.php", re.I)),
        ("acces_fichier_sensible", re.compile(r"/etc/passwd", re.I)),
    ],
    "dns.log": [
        ("domaine_suspect", re.compile(r"c2-demo\.example\.invalid", re.I)),
        ("requete_txt", re.compile(r"type=TXT", re.I)),
    ],
}


def analyser_journal(nom_fichier):
    chemin = DOSSIER_LOGS / nom_fichier

    if not chemin.exists():
        raise FileNotFoundError(f"Journal introuvable : {chemin}")

    evenements = []

    with chemin.open("r", encoding="utf-8", errors="replace") as fichier:
        for numero, ligne in enumerate(fichier, start=1):
            ligne = ligne.rstrip("\n")

            for categorie, motif in REGLES[nom_fichier]:
                if motif.search(ligne):
                    evenements.append({
                        "journal": nom_fichier,
                        "ligne": numero,
                        "categorie": categorie,
                        "contenu_original": ligne
                    })

    return {
        "journal": nom_fichier,
        "date_analyse": datetime.now().isoformat(timespec="seconds"),
        "nombre_lignes_analysees": sum(1 for _ in chemin.open(
            "r", encoding="utf-8", errors="replace"
        )),
        "nombre_evenements_detectes": len(evenements),
        "evenements": evenements
    }


def main():
    DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)

    for nom in REGLES:
        resultat = analyser_journal(nom)

        sortie = DOSSIER_RESULTATS / f"{nom}.pretraite.json"
        sortie.write_text(
            json.dumps(resultat, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

        print(f"{nom} : {resultat['nombre_lignes_analysees']} lignes analysées")
        print(f"  Événements détectés : {resultat['nombre_evenements_detectes']}")
        print(f"  Résultat : {sortie}")


if __name__ == "__main__":
    main()
