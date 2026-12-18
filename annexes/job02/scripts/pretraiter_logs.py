
#!/usr/bin/env python3

import json
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parents[2]
DOSSIER_LOGS = BASE_DIR / "donnees" / "logs"
DOSSIER_RESULTATS = BASE_DIR / "job02" / "resultats"

SEUIL_SSH = 10

REGLES = {
    "auth.log": [
        ("connexion_ssh_reussie",
         re.compile(r"Accepted (password|publickey)", re.I)),
        ("creation_compte", re.compile(r"useradd", re.I)),
        ("modification_compte", re.compile(r"usermod", re.I)),
        ("modification_cles_ssh", re.compile(r"authorized_keys", re.I)),
        ("modification_cron", re.compile(r"CRON.*(REPLACE|CMD)", re.I)),
    ],
    "access.log": [
        ("reconnaissance_gobuster", re.compile(r"gobuster", re.I)),
        ("outil_sqlmap", re.compile(r"sqlmap", re.I)),
        ("tentative_sqli",
         re.compile(r"SLEEP\s*\(|UNION\s+SELECT|information_schema", re.I)),
        ("script_php_uploads", re.compile(r"/uploads/[^ ?]*\.php", re.I)),
        ("acces_fichier_sensible", re.compile(r"/etc/passwd", re.I)),
    ],
    "dns.log": [
        ("domaine_suspect",
         re.compile(r"c2-demo\.example\.invalid", re.I)),
        ("requete_txt", re.compile(r"type=TXT", re.I)),
    ],
}

MOTIF_ECHEC_SSH = re.compile(
    r"Failed password for (?:invalid user )?(\S+) "
    r"from ((?:\d{1,3}\.){3}\d{1,3})",
    re.I
)


def analyser_journal(nom_fichier):
    chemin = DOSSIER_LOGS / nom_fichier

    if not chemin.exists():
        raise FileNotFoundError(f"Journal introuvable : {chemin}")

    evenements = []
    groupes_ssh = defaultdict(
        lambda: {"lignes": [], "utilisateurs": [], "contenus": []}
    )

    with chemin.open("r", encoding="utf-8", errors="replace") as fichier:
        lignes = fichier.readlines()

    for numero, ligne in enumerate(lignes, start=1):
        ligne = ligne.rstrip("\n")

        # Regroupement des échecs SSH par adresse IP
        if nom_fichier == "auth.log":
            correspondance = MOTIF_ECHEC_SSH.search(ligne)

            if correspondance:
                utilisateur = correspondance.group(1)
                adresse_ip = correspondance.group(2)

                groupe = groupes_ssh[adresse_ip]
                groupe["lignes"].append(numero)
                groupe["utilisateurs"].append(utilisateur)
                groupe["contenus"].append(ligne)

        # Application des autres règles
        for categorie, motif in REGLES[nom_fichier]:
            if motif.search(ligne):
                evenements.append({
                    "journal": nom_fichier,
                    "ligne": numero,
                    "categorie": categorie,
                    "contenu_original": ligne
                })

    # Création d'un événement par adresse IP SSH
    for adresse_ip, groupe in groupes_ssh.items():
        nombre = len(groupe["lignes"])

        evenements.append({
            "journal": nom_fichier,
            "categorie": "groupe_echecs_ssh",
            "adresse_ip": adresse_ip,
            "nombre_tentatives": nombre,
            "utilisateurs_cibles": sorted(set(groupe["utilisateurs"])),
            "lignes": groupe["lignes"],
            "volume_eleve": nombre >= SEUIL_SSH,
            "contenus_originaux": groupe["contenus"]
        })

    evenements.sort(
        key=lambda evenement: min(
            evenement.get("lignes", [evenement.get("ligne", 0)])
        )
    )

    return {
        "journal": nom_fichier,
        "date_analyse": datetime.now().isoformat(timespec="seconds"),
        "nombre_lignes_analysees": len(lignes),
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
