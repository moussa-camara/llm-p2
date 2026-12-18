"""API de prise de notes (FICTIVE) - support du Job 03.
À exécuter uniquement dans la VM/le conteneur du TP, jamais exposée sur un réseau réel.
"""
import base64
import json
import os
from pathlib import Path
import random
import sqlite3

import requests
import yaml
from flask import Flask, jsonify, redirect, request

app = Flask(__name__)
SECRET_KEY = "n0tes-s3cret-2024"
DB = str(Path(__file__).resolve().parent / "notes.db")


def db():
    return sqlite3.connect(DB)


def make_token(user, role):
    return base64.b64encode(json.dumps({"user": user, "role": role}).encode()).decode()


def current_user():
    raw = request.headers.get("Authorization", "")
    return json.loads(base64.b64decode(raw))


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    row = db().execute("SELECT id, role FROM users WHERE name=? AND password=?",
                       (data["name"], data["password"])).fetchone()
    if not row:
        return jsonify({"error": "invalid credentials"}), 401
    return jsonify({"token": make_token(data["name"], row[1])})


@app.route("/notes/<int:note_id>")
def get_note(note_id):
    user = current_user()
    row = db().execute("SELECT id, owner, body FROM notes WHERE id=?", (note_id,)).fetchone()

    if row is None:
        return jsonify({"error": "not found"}), 404

    if row[1] != user["user"]:
        return jsonify({"error": "forbidden"}), 403

    return jsonify({"id": row[0], "owner": row[1], "body": row[2]})


@app.route("/search")
def search():
    term = request.args.get("q", "")
    rows = db().execute(
        "SELECT id, body FROM notes WHERE body LIKE ?",
        (f"%{term}%",)
    ).fetchall()
    return jsonify(rows)


@app.route("/profile", methods=["PUT"])
def update_profile():
    user = current_user()
    profile = {"name": user["user"], "role": user["role"], "bio": ""}
    donnees = request.get_json() or {}
    for champ in ("name", "bio"):
        if champ in donnees:
            profile[champ] = donnees[champ]
    return jsonify(profile)


@app.route("/preview")
def preview():
    url = request.args["url"]
    return requests.get(url).text[:2000]


@app.route("/import", methods=["POST"])
def import_notes():
    data = yaml.load(request.data, Loader=yaml.Loader)
    return jsonify({"imported": len(data)})


@app.route("/export")
def export_notes():
    name = request.args.get("name", "export")
    os.system("zip -r /tmp/" + name + ".zip /var/notes")
    return jsonify({"file": "/tmp/" + name + ".zip"})


@app.route("/reset-password", methods=["POST"])
def reset_password():
    token = str(random.randint(100000, 999999))
    return jsonify({"reset_token": token})


@app.route("/go")
def go():
    return redirect(request.args.get("next", "/"))


@app.route("/admin/stats")
def stats():
    user = current_user()
    if user["role"] == "admin":
        return jsonify({"users": db().execute("SELECT COUNT(*) FROM users").fetchone()[0]})
    return jsonify({"error": "forbidden"}), 403


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
