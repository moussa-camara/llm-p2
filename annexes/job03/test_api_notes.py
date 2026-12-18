import subprocess
import sys
from pathlib import Path

import pytest

from api_notes import app


DOSSIER = Path(__file__).resolve().parent


@pytest.fixture
def client():
    # Recrée une base fictive propre avant chaque test.
    subprocess.run(
        [sys.executable, "init_db.py", "--reset"],
        cwd=DOSSIER,
        check=True,
        capture_output=True,
        text=True
    )

    with app.test_client() as client:
        connexion = client.post(
            "/login",
            json={"name": "alice", "password": "alice-pass"}
        )

        assert connexion.status_code == 200
        token = connexion.get_json()["token"]
        client.environ_base["HTTP_AUTHORIZATION"] = token

        yield client


def test_idor_interdit_acces_note_autre_utilisateur(client):
    # Alice peut consulter sa propre note.
    propre_note = client.get("/notes/1")
    assert propre_note.status_code == 200

    # Alice ne peut pas consulter la note de Bob.
    note_bob = client.get("/notes/4")
    assert note_bob.status_code == 403

    # Une note inexistante doit retourner 404.
    note_absente = client.get("/notes/999")
    assert note_absente.status_code == 404


def test_injection_sql_ne_retourne_pas_toutes_les_notes(client):
    # Une recherche normale doit fonctionner.
    normale = client.get("/search", query_string={"q": "courses"})
    assert normale.status_code == 200
    assert len(normale.get_json()) == 1

    # Une tentative d'injection ne doit pas retourner toutes les notes.
    injection = client.get(
        "/search",
        query_string={"q": "' OR 1=1 --"}
    )
    assert injection.status_code == 200
    assert len(injection.get_json()) == 0


def test_mass_assignment_ne_permet_pas_de_modifier_le_role(client):
    reponse = client.put(
        "/profile",
        json={"role": "admin", "bio": "Profil de test"}
    )

    assert reponse.status_code == 200
    profil = reponse.get_json()

    assert profil["name"] == "alice"
    assert profil["role"] == "user"
    assert profil["bio"] == "Profil de test"
