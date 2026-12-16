"""Base de référence : les chiffres officiels (INSEE) que VeriSource utilise pour juger.

Le LLM ne juge jamais "de mémoire" : toute comparaison passe par ce fichier.
"""
import csv
from dataclasses import dataclass
from pathlib import Path

CHEMIN_PAR_DEFAUT = Path(__file__).resolve().parent.parent / "data" / "indicateurs.csv"


@dataclass
class Indicateur:
    id: str
    theme: str          # emploi | prix | dette
    nom: str
    mots_cles: list
    valeur: float
    unite: str          # "%", "% du PIB", "Md€", "millions", ...
    periode: str        # ex. 2026-T3 ou 2026-11
    statut: str         # définitif | provisoire
    source: str
    url: str


DEFINITIONS = {  # US10 : définitions simples pour les primo-votants
    "emploi": "Taux de chômage au sens du BIT : part des personnes actives (qui travaillent ou cherchent "
              "un emploi) qui n’ont pas travaillé du tout la semaine de l’enquête, sont disponibles et "
              "cherchent activement un emploi.",
    "prix": "Inflation : hausse des prix à la consommation sur un an, mesurée par l’Insee avec l’indice "
            "des prix à la consommation (IPC).",
    "dette": "Dette publique au sens de Maastricht : ce que doivent l’État, les collectivités et la Sécurité "
             "sociale. On l’exprime en milliards d’euros ou en % du PIB (la richesse produite en un an).",
}


def charger(chemin=CHEMIN_PAR_DEFAUT):
    """Lit un CSV d'indicateurs (chemin ou fichier ouvert, US15) et renvoie la liste des indicateurs."""
    import io
    if hasattr(chemin, "read"):
        contenu = chemin.read()
        f = io.StringIO(contenu.decode("utf-8") if isinstance(contenu, bytes) else contenu)
    else:
        f = open(chemin, encoding="utf-8")
    with f:
        return [
            Indicateur(
                id=l["id"], theme=l["theme"], nom=l["indicateur"],
                mots_cles=l["mots_cles"].split("|"), valeur=float(l["valeur"]),
                unite=l["unite"], periode=l["periode"], statut=l["statut"],
                source=l["source"], url=l["url"],
            )
            for l in csv.DictReader(f)
        ]


def plus_recent(indicateurs, theme, unite_commence_par):
    """Indicateur le plus récent d'un thème dont l'unité commence par `unite_commence_par`."""
    candidats = [i for i in indicateurs
                 if i.theme == theme and i.unite.startswith(unite_commence_par)]
    return max(candidats, key=lambda i: i.periode, default=None)
