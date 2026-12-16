"""Mesure la précision des verdicts sur un jeu de test (critère d'acceptation US3).

Usage :
    python evaluation.py data/jeu_de_test.csv     # 20 déclarations tirées de fact-checks publiés

Le CSV doit avoir les colonnes : texte, verdict_attendu
"""
import csv
import sys

from verisource import analyser, charger

chemin = sys.argv[1] if len(sys.argv) > 1 else "data/jeu_de_test.csv"
base = charger()
justes, lignes = 0, list(csv.DictReader(open(chemin, encoding="utf-8")))

for l in lignes:
    resultats = analyser(l["texte"], base)
    obtenu = resultats[0].verdict if resultats else "INVÉRIFIABLE"
    ok = obtenu == l["verdict_attendu"]
    justes += ok
    print(f"{'OK ' if ok else 'KO '} attendu={l['verdict_attendu']:<13} obtenu={obtenu:<13} {l['texte']}")

print(f"\nScore : {justes}/{len(lignes)} verdicts corrects ({100 * justes / len(lignes):.0f} %)")
print("Objectif du MVP : au moins 14/20.")
