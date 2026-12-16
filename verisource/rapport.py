"""Sorties : copie d'un verdict (US11) et rapport téléchargeable (US6, US13)."""
from datetime import date


def verdict_copiable(v):
    """US11 : le verdict et sa source, prêts à coller dans un article."""
    lignes = [f"« {v.affirmation.texte} » — {v.verdict}", v.explication]
    if v.indicateur:
        lignes.append(f"Source : {v.indicateur.source} — {v.indicateur.url}")
    return "\n".join(lignes)


def rapport_markdown(extraits):
    """US6 / US13 : rapport de vérification, un bloc par extrait analysé.
    `extraits` = liste de (texte, liste de verdicts)."""
    out = [f"# Rapport VeriSource — {date.today():%d/%m/%Y}", ""]
    for n, (texte, verdicts) in enumerate(extraits, 1):
        out += [f"## Extrait {n}", "", f"> {texte.strip()}", ""]
        if not verdicts:
            out += ["Aucune affirmation chiffrée détectée.", ""]
        for v in verdicts:
            out += [f"- **{v.verdict}** — « {v.affirmation.texte} »", f"  {v.explication}"]
            if v.alerte_periode:
                out.append(f"  {v.alerte_periode}")
            if v.indicateur:
                out.append(f"  Source : [{v.indicateur.source}]({v.indicateur.url})")
        out.append("")
    out.append("_VeriSource vérifie des chiffres, pas des opinions. L’outil aide à juger, il ne remplace pas votre jugement._")
    return "\n".join(out)

