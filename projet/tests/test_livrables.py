from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]

FICHIERS_ATTENDUS = [
    "annexes/job01/analyser_logs.py",
    "annexes/job01/evaluer.py",
    "annexes/job02/scripts/pretraiter_logs.py",
    "annexes/job03/rapport_job03.md",
    "annexes/job04/rapport_job04.md",
    "annexes/job05/rapport_job05.md",
    "projet/note_gouvernance.md",
    "projet/registre_risques_modele.md",
]


def test_livrables_principaux_presents():
    absents = [
        fichier for fichier in FICHIERS_ATTENDUS
        if not (RACINE / fichier).is_file()
    ]
    assert not absents, f"Livrables manquants : {absents}"
