# Fiche de données

## `indicateurs.csv` — base de référence

| Champ | Contenu |
| --- | --- |
| Origine | Publications « Informations Rapides » de l’Insee (liens dans la colonne `url`) |
| Indicateurs | Taux de chômage BIT et nombre de chômeurs (T2 et T3 2026), inflation IPC sur un an (oct. et nov. 2026), dette publique de Maastricht en % du PIB, en Md€ et sa variation trimestrielle (T1 et T2 2026) |
| Collecte | Manuelle, le 16/12/2026, à partir des pages Insee |
| Mise à jour | À refaire à chaque nouvelle publication Insee (US15) |
| Licence | Données Insee réutilisables librement avec mention de la source (Licence ouverte / Etalab) |
| Limites | L’inflation de novembre 2026 est une estimation **provisoire**. Pas encore de déficit public ni de séries longues (d’où le verdict INCERTAIN pour « jamais depuis 40 ans »). |

## `jeu_de_test.csv` — à constituer (Marc)

20 déclarations réelles tirées de fact-checks déjà publiés (AFP Factuel, Les Décodeurs…), colonnes `texte,verdict_attendu,source_factcheck`. C’est ce jeu qui mesure le critère d’acceptation (≥ 14/20).

## Données personnelles

Aucune. Uniquement des statistiques publiques et des déclarations publiques.
