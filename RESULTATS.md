# Réel / Simulé / À faire

| User story | Priorité | État | Où dans le code |
| --- | --- | --- | --- |
| US1 Coller un texte | Must | Réel | `app.py` (message si vide) |
| US2 Liste des affirmations chiffrées | Must | Réel (règles) / LLM codé, non testé | `extraction.py` |
| US3 Verdict | Must | Réel | `verification.py` |
| US4 Chiffre officiel + source | Must | Réel | `verification.py`, `app.py` |
| US5 Prévenir si pas sûr | Should | Réel | verdict INCERTAIN |
| US6 Télécharger le rapport | Could | Réel | `rapport.py`, bouton de téléchargement |
| US8 Explication courte | Should | Réel | `verification.py` |
| US9 Choisir un thème | Could | Réel | `analyser(..., theme)`, boutons Thème |
| US10 Définitions des indicateurs | Could | Réel | `reference.DEFINITIONS`, barre latérale |
| US11 Copier verdict + source | Could | Réel | `rapport.verdict_copiable` |
| US12 Alerte période différente | Should | Réel (années citées) | `verification._alerte_periode` |
| US13 Plusieurs extraits à la suite | Could | Réel | séparateur `---` |
| US15 Mettre à jour la base par CSV | Should | Réel | import CSV dans la barre latérale |
| Jeu de test réel (20 fact-checks) | — | À faire | Marc |

## Résultats mesurés

| Jeu | Score | Commentaire |
| --- | --- | --- |
| `jeu_de_test.csv` (fact-checks réels) | à mesurer | C’est ce score qui compte pour le critère ≥ 14/20. |
