"""Verdict d'une affirmation chiffrée (US3, US4, US5, US8, US12).

Le verdict est calculé par comparaison numérique avec la base de référence :
il est donc reproductible et toujours accompagné de sa source.
"""
from dataclasses import dataclass

from .extraction import Affirmation
from .reference import Indicateur, plus_recent

EXACT, INEXACT, TROMPEUR, INCERTAIN, INVERIFIABLE = (
    "EXACT", "INEXACT", "TROMPEUR", "INCERTAIN", "INVÉRIFIABLE")

SEUIL_EXACT = 0.03      # écart relatif ≤ 3 %  → exact (arrondi acceptable)
SEUIL_TROMPEUR = 0.15   # écart relatif ≤ 15 % → trompeur (proche mais arrangé)

MOTS_HISTORIQUES = ["jamais", "record", "historique", "depuis", "plus bas", "plus haut"]
MOTS_BAISSE = ["baiss", "diminu", "recul", "réduit", "chute"]
MOTS_HAUSSE = ["hausse", "augment", "grimp", "explos", "progress"]


@dataclass
class Verdict:
    affirmation: Affirmation
    verdict: str
    explication: str
    indicateur: Indicateur | None = None
    alerte_periode: str | None = None   # US12


def _alerte_periode(a, ind):
    """US12 : signale quand l'affirmation vise une autre année que le chiffre officiel."""
    import re
    annees = re.findall(r"\b(19\d{2}|20\d{2})\b", a.texte)
    if ind and annees and all(an != ind.periode[:4] for an in annees):
        return (f"Attention : l’affirmation parle de {', '.join(annees)}, mais le chiffre officiel "
                f"comparé porte sur {ind.periode}. La comparaison peut être trompeuse.")
    return None


def _choisir_indicateur(a, base):
    t = a.texte.lower()
    if a.theme == "emploi":
        return plus_recent(base, "emploi", "millions" if a.unite == "millions" else "%")
    if a.theme == "prix":
        return plus_recent(base, "prix", "%")
    if a.theme == "dette":
        if a.unite == "%":
            return plus_recent(base, "dette", "% du PIB")
        if a.unite == "Md€":
            variation = any(m in t for m in MOTS_BAISSE + MOTS_HAUSSE)
            cible = "dette_variation" if variation else "dette_montant"
            return max((i for i in base if i.id.startswith(cible)), key=lambda i: i.periode, default=None)
    return None


def _decimales(x):
    s = f"{x:g}"
    return len(s.split(".")[1]) if "." in s else 0


def verifier(a, base):
    """Compare une affirmation au chiffre officiel le plus récent et renvoie un Verdict."""
    t = a.texte.lower()
    if "déficit" in t or "deficit" in t:  # pas encore dans la base de référence
        return Verdict(a, INVERIFIABLE, "Le déficit public n’est pas encore dans notre base de référence.")
    ind = _choisir_indicateur(a, base)
    if ind and a.valeur is None and any(m in t for m in MOTS_HISTORIQUES):
        return Verdict(a, INCERTAIN, f"Le chiffre officiel le plus récent est {ind.valeur:g} {ind.unite} "
                       f"({ind.periode}). Comparer à des décennies passées sort de notre base : à vérifier vous-même.", ind)
    if ind is None or a.valeur is None:
        return Verdict(a, INVERIFIABLE,
                       "Aucun indicateur officiel de notre base ne correspond à ce chiffre.")

    ref = f"{ind.valeur:g} {ind.unite} ({ind.periode}{', provisoire' if ind.statut == 'provisoire' else ''})"

    # Sens de variation contredit (ex. « la dette a baissé » alors qu'elle a augmenté)
    if ind.id.startswith("dette_variation") and any(m in t for m in MOTS_BAISSE):
        return Verdict(a, INEXACT,
                       f"La dette n’a pas baissé : elle a augmenté de {ref} selon l’Insee.", ind)

    ecart = abs(a.valeur - ind.valeur) / ind.valeur
    arrondi_correct = round(ind.valeur, _decimales(a.valeur)) == a.valeur  # « 3 % » pour 2,9 %
    if any(m in t for m in MOTS_HISTORIQUES):
        verdict = INCERTAIN
        expl = (f"Le chiffre officiel le plus récent est {ref}. L’affirmation compare à une période "
                f"passée que notre base ne couvre pas : à vérifier vous-même.")
    elif arrondi_correct or ecart <= SEUIL_EXACT:
        verdict, expl = EXACT, f"Le chiffre annoncé correspond au chiffre officiel : {ref}."
    elif ecart <= SEUIL_TROMPEUR:
        verdict, expl = TROMPEUR, f"Le chiffre annoncé est proche mais pas exact : le chiffre officiel est {ref}."
    else:
        verdict, expl = INEXACT, f"Le chiffre annoncé ({a.valeur:g} {a.unite}) est loin du chiffre officiel : {ref}."
    return Verdict(a, verdict, expl, ind, _alerte_periode(a, ind))
