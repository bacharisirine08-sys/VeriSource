"""VeriSource : vérification des affirmations chiffrées du débat politique."""
from .extraction import extraire
from .reference import DEFINITIONS, charger
from .verification import verifier


def analyser(texte, base=None, theme=None):
    """Point d'entrée unique : texte → liste de verdicts sourcés.
    `theme` (US9) : "emploi", "prix" ou "dette" pour ne garder que ce thème ; None = tous."""
    base = base or charger()
    affirmations = [a for a in extraire(texte) if theme in (None, a.theme)]
    return [verifier(a, base) for a in affirmations]
