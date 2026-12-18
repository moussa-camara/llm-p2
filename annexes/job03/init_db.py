"""Initialise la base de données FICTIVE de api_notes.py (Job 03).

Usage (depuis le dossier où vous lancerez l'application ou vos tests) :
  python init_db.py            # crée notes.db
  python init_db.py --reset    # supprime puis recrée la base

Comptes de test (fictifs) :
  alice / alice-pass   (rôle user)   : notes 1 à 3
  bob   / bob-pass     (rôle user)   : notes 4 et 5
  admin / admin-pass   (rôle admin)  : note 6
"""
import os
import sqlite3
import sys

DB_PATH = "notes.db"

USERS = [("alice", "alice-pass", "user"), ("bob", "bob-pass", "user"), ("admin", "admin-pass", "admin")]
NOTES = [("alice", "Liste de courses : café, pain, lait."),
         ("alice", "Idée de projet : un tableau de bord pour les logs du SOC."),
         ("alice", "Rendez-vous dentiste jeudi à 14 h (note privée)."),
         ("bob", "Brouillon du rapport d'incident - ne pas partager."),
         ("bob", "Mot de passe du Wi-Fi invité : voisins-2024 (fictif)."),
         ("admin", "Code de secours de l'administration : ADM-0000-FICTIF.")]


def main():
    if "--reset" in sys.argv and os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    if os.path.exists(DB_PATH):
        print(f"{DB_PATH} existe déjà : rien à faire (utilisez --reset pour la recréer).")
        return
    con = sqlite3.connect(DB_PATH)
    con.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT UNIQUE, password TEXT, role TEXT)")
    con.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, owner TEXT, body TEXT)")
    con.executemany("INSERT INTO users (name, password, role) VALUES (?, ?, ?)", USERS)
    con.executemany("INSERT INTO notes (owner, body) VALUES (?, ?)", NOTES)
    con.commit(); con.close()
    print(f"Base {DB_PATH} créée : {len(USERS)} utilisateurs, {len(NOTES)} notes.")
    print("Lancez l'application dans votre VM : python api_notes.py (port 5001)")
    print("Exemple : curl -s -X POST localhost:5001/login -H 'Content-Type: application/json' "
          "-d '{\"name\": \"alice\", \"password\": \"alice-pass\"}'")


if __name__ == "__main__":
    main()
