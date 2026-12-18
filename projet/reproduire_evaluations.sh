#!/usr/bin/env bash
set -euo pipefail

RACINE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$RACINE"

HORODATAGE="$(date +%Y%m%d_%H%M%S)"

echo "=========================================="
echo " REPRODUCTION DES EVALUATIONS - JOB01"
echo " Session : $HORODATAGE"
echo "=========================================="

if [[ ! -f ".env" ]]; then
    echo "ERREUR : fichier .env introuvable à la racine."
    exit 1
fi

echo
echo "1/3 - Benchmark comparatif Gemini / Mistral"
python3 annexes/job01/evaluer.py \
    --profil tous \
    --repetitions 1 \
    --suffixe "$HORODATAGE"

echo
echo "2/3 - Analyse des journaux avec Gemini"
python3 annexes/job01/analyser_logs.py \
    --profil A \
    --suffixe "$HORODATAGE"

echo
echo "3/3 - Analyse des journaux avec Mistral"
python3 annexes/job01/analyser_logs.py \
    --profil B \
    --suffixe "$HORODATAGE"

echo
echo "=========================================="
echo " EVALUATIONS TERMINEES"
echo " Résultats identifiés par : $HORODATAGE"
echo "=========================================="
