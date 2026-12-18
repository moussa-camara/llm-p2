"""Client LLM compatible avec toute API de type OpenAI (/chat/completions), avec deux profils.

Profil par défaut (variables LLM_*) et profil "B" (variables LLM_B_*) pour comparer deux modèles,
par exemple un modèle en ligne et un modèle local.

  LLM_BASE_URL, LLM_API_KEY, LLM_MODEL            -> profil par défaut
  LLM_B_BASE_URL, LLM_B_API_KEY, LLM_B_MODEL      -> profil "B"

Configuration : variables d'environnement ou fichier .env à côté du script.
Ne JAMAIS écrire une clé dans le code ni la pousser sur GitHub (.env doit être dans .gitignore).

Usage de test :
  python llm_client.py modeles [B]   # liste les modèles accessibles avec la clé du profil
  python llm_client.py test [B]      # envoie un message de test et affiche latence et usage
"""
import os
import sys
import time
from pathlib import Path

import requests


def _charger_env():
    for dossier in (Path.cwd(), Path(__file__).resolve().parent):
        chemin = dossier / ".env"
        if chemin.is_file():
            for ligne in chemin.read_text(encoding="utf-8").splitlines():
                ligne = ligne.strip()
                if not ligne or ligne.startswith("#") or "=" not in ligne:
                    continue
                cle, valeur = ligne.split("=", 1)
                os.environ.setdefault(cle.strip(), valeur.strip().strip('"').strip("'"))
            return


_charger_env()


def _config(profil=""):
    p = "LLM_" if not profil else f"LLM_{profil}_"
    base = os.environ.get(p + "BASE_URL", "http://localhost:11434/v1" if not profil else "").rstrip("/")
    if not base:
        raise RuntimeError(f"{p}BASE_URL n'est pas défini (voir .env).")
    key = os.environ.get(p + "API_KEY", "")
    model = os.environ.get(p + "MODEL", "")
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    return base, model, headers


def ask_detail(messages, temperature=0.0, timeout=120, max_retries=3, profil=""):
    """Renvoie un dict : texte, latence_s, usage (tokens, si fournis par l'API), modele."""
    base, model, headers = _config(profil)
    if not model:
        raise RuntimeError("Le modèle n'est pas défini (LLM_MODEL / LLM_B_MODEL).")
    payload = {"model": model, "messages": messages, "temperature": temperature}
    for tentative in range(max_retries + 1):
        t0 = time.time()
        r = requests.post(f"{base}/chat/completions", headers=headers, json=payload, timeout=timeout)
        if r.status_code in (429, 500, 503) and tentative < max_retries:
            attente = float(r.headers.get("Retry-After", 0) or 0) or 5 * (2 ** tentative)
            print(f"[llm_client] HTTP {r.status_code}, nouvelle tentative dans {attente:.0f} s...", file=sys.stderr)
            time.sleep(attente)
            continue
        if not r.ok:
            raise RuntimeError(f"Erreur API HTTP {r.status_code} : {r.text[:300]}")
        data = r.json()
        return {"texte": data["choices"][0]["message"]["content"], "latence_s": time.time() - t0,
                "usage": data.get("usage", {}), "modele": model}


def ask(messages, temperature=0.0, timeout=120, max_retries=3, profil=""):
    """Version simple : renvoie uniquement le texte de la réponse."""
    return ask_detail(messages, temperature, timeout, max_retries, profil)["texte"]


def lister_modeles(profil=""):
    base, _, headers = _config(profil)
    r = requests.get(f"{base}/models", headers=headers, timeout=30)
    if not r.ok:
        raise RuntimeError(f"Erreur API HTTP {r.status_code} : {r.text[:300]}")
    return sorted(m["id"].removeprefix("models/") for m in r.json().get("data", []))


if __name__ == "__main__":
    commande = sys.argv[1] if len(sys.argv) > 1 else "test"
    profil = sys.argv[2] if len(sys.argv) > 2 else ""
    if commande == "modeles":
        for nom in lister_modeles(profil):
            print(nom)
    else:
        r = ask_detail([{"role": "user", "content": "Réponds uniquement par le mot : OK"}], profil=profil)
        print(r["texte"], f"| {r['latence_s']:.1f} s | usage : {r['usage']} | modèle : {r['modele']}")
