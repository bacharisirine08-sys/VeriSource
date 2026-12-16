# VeriSource

Application IA de vérification des affirmations chiffrées du débat politique (présidentielle 2027).

On colle un texte (déclaration, extrait de débat, post) ; VeriSource repère les affirmations chiffrées sur **l’emploi, les prix et la dette publique**, les compare aux **chiffres officiels de l’Insee** et renvoie pour chacune un verdict (EXACT, INEXACT, TROMPEUR, INCERTAIN, INVÉRIFIABLE) avec sa source.

Projet du Hackathon IA, Bachelor 2, ECE Paris — Marc, Louis, Mahmoud, Sirine.

## Installation

Python 3.10 ou plus.

```bash
git clone https://github.com/bacharisirine08-sys/VeriSource.git
cd VeriSource
pip install -r requirements.txt
```

## Lancer l’application

```bash
streamlit run app.py
```

Sans configuration, l’application tourne en **mode règles** (pas de LLM). Pour activer l’extraction par IA, définir une API compatible OpenAI (Mistral, OpenAI, Groq, Ollama en local…) :

```bash
export VERISOURCE_LLM_URL=https://api.mistral.ai/v1
export VERISOURCE_LLM_KEY=votre_cle
export VERISOURCE_LLM_MODEL=mistral-small-latest
```

(Sous Windows PowerShell : `$env:VERISOURCE_LLM_URL="..."`.) Ne jamais committer de clé API.

## Mesurer la précision

```bash
python evaluation.py data/jeu_de_test.csv     # vrai jeu de test (fact-checks publiés)
```

## Comment ça marche

```
texte ──► extraction.py ──► affirmations chiffrées ──► verification.py ──► verdict + source
          (LLM ou règles)    (thème, valeur, unité)    (comparaison avec data/indicateurs.csv)
```

- `verisource/extraction.py` : repère les affirmations chiffrées (LLM si configuré, sinon règles) et relit le nombre et l’unité.
- `verisource/reference.py` : charge la base de chiffres officiels `data/indicateurs.csv`.
- `verisource/verification.py` : compare au chiffre officiel le plus récent. Le verdict n’est jamais produit « de mémoire » par le LLM.
- `app.py` : interface Streamlit (écrans de la maquette Figma).

Règles de verdict : arrondi correct ou écart ≤ 3 % → EXACT ; écart ≤ 15 % → TROMPEUR ; au-delà → INEXACT ; comparaison historique (« jamais », « record ») → INCERTAIN ; aucun indicateur → INVÉRIFIABLE.

## Données

Voir [`data/FICHE_DONNEES.md`](data/FICHE_DONNEES.md). Aucune donnée personnelle.

## Usage de l’IA générative

Conformément aux règles du hackathon : une partie du code et des documents a été rédigée avec l’aide de Claude (Anthropic), puis relue et adaptée par l’équipe.

## État du projet

Voir [`RESULTATS.md`](RESULTATS.md) (tableau Réel / Simulé / À faire).
