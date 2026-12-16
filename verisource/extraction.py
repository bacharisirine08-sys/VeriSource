"""Extraction des affirmations chiffrées (US2).

Deux modes :
- LLM (si VERISOURCE_LLM_URL est configuré) : le modèle repère les affirmations,
  même reformulées, et renvoie du JSON ;
- règles (repli, sans clé) : une phrase est retenue si elle contient un nombre
  et un mot-clé d'un des 3 thèmes.
Dans les deux cas, le nombre et l'unité sont relus ici par des règles, pour ne
pas dépendre d'un chiffre "inventé" par le modèle.
"""
import json
import re
from dataclasses import dataclass

from . import llm

THEMES = {
    "emploi": ["chômage", "chomage", "chômeurs", "chomeurs", "sans emploi", "emploi"],
    "prix": ["inflation", "prix", "pouvoir d'achat", "vie chère"],
    "dette": ["dette", "déficit", "deficit"],
}

# 8,2 % | 119 % | 100 milliards | 3 595,5 Md€ | 2,6 millions
NOMBRE = re.compile(
    r"(?P<n>\d{1,3}(?:[  .]\d{3})*(?:,\d+)?|\d+(?:[.,]\d+)?)\s*"
    r"(?P<u>%|pour ?cent|points?|milliards?|md\s?€|md|millions?)?",
    re.IGNORECASE,
)


@dataclass
class Affirmation:
    texte: str
    theme: str | None
    valeur: float | None
    unite: str | None     # "%", "Md€", "millions" ou None


def _theme(phrase):
    p = phrase.lower()
    for theme, mots in THEMES.items():
        if any(m in p for m in mots):
            return theme
    return None


def lire_nombre(phrase):
    """Renvoie (valeur, unité normalisée) du premier nombre significatif de la phrase."""
    for m in NOMBRE.finditer(phrase):
        brut, u = m.group("n"), (m.group("u") or "").lower()
        if not u and len(brut) == 4 and brut.startswith(("19", "20")):
            continue  # c'est une année, pas un chiffre à vérifier
        valeur = float(brut.replace(" ", "").replace(" ", "").replace(".", "").replace(",", "."))
        if u in ("%", "pour cent", "pourcent", "point", "points"):
            return valeur, "%"
        if u.startswith(("milliard", "md")):
            return valeur, "Md€"
        if u.startswith("million"):
            return valeur, "millions"
        if not u:
            continue  # nombre sans unité ("40 ans") : on cherche le suivant
    return None, None


def _par_regles(texte):
    phrases = re.split(r"(?<=[.!?…])\s+|\n+|(?<=[»])\s*,?\s*(?=«)", texte)
    sorties = []
    # « le chômage baisse et la dette augmente » = deux affirmations
    phrases = [m for p in phrases for m in re.split(r",?\s+et\s+(?=(?:la|le|les|l’|l')\s?)", p)]
    for p in phrases:
        p = p.strip(" «»\"")
        theme = _theme(p)
        valeur, unite = lire_nombre(p)
        historique = any(m in p.lower() for m in ("jamais", "record", "historique"))
        if theme and (valeur is not None or historique):
            sorties.append(Affirmation(p, theme, valeur, unite))
    return sorties


PROMPT = """Tu es un assistant de fact-checking neutre. Dans le texte ci-dessous,
liste UNIQUEMENT les affirmations factuelles chiffrées sur l'emploi/chômage,
les prix/inflation ou la dette/déficit publics. Ignore les opinions.
Réponds en JSON strict : [{"texte": "<la phrase exacte>", "theme": "emploi|prix|dette"}]

Texte :
"""


def extraire(texte):
    """Liste des affirmations chiffrées du texte (US1, US2)."""
    if not texte or not texte.strip():
        return []
    if llm.est_configure():
        try:
            reponse = llm.completer(PROMPT + texte)
            debut, fin = reponse.find("["), reponse.rfind("]") + 1
            items = json.loads(reponse[debut:fin])
            sorties = []
            for it in items:
                valeur, unite = lire_nombre(it["texte"])
                if valeur is not None:
                    sorties.append(Affirmation(it["texte"], it.get("theme") or _theme(it["texte"]), valeur, unite))
            return sorties
        except Exception:
            pass  # en cas de problème avec le LLM, on se replie sur les règles
    return _par_regles(texte)
