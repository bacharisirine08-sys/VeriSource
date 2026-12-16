"""Interface Streamlit de VeriSource (écrans de la maquette Figma).

Lancement :  streamlit run app.py
Chaque bloc indique la user story qu'il réalise (voir le document des user stories).
"""
import streamlit as st

from verisource import DEFINITIONS, analyser, charger, llm
from verisource.rapport import rapport_markdown, verdict_copiable

COULEURS = {"EXACT": "#15803D", "INEXACT": "#B91C1C", "TROMPEUR": "#B45309",
            "INCERTAIN": "#64748B", "INVÉRIFIABLE": "#64748B"}
THEMES = {"Auto (tous)": None, "Emploi": "emploi", "Prix": "prix", "Dette": "dette"}

st.set_page_config(page_title="VeriSource", page_icon="✔", layout="centered")

# --- US15 : mise à jour de la base d'indicateurs officiels par CSV -------------------
with st.sidebar:
    st.header("Base de référence")
    fichier = st.file_uploader("Remplacer la base (CSV au format de data/indicateurs.csv)", type="csv")
    try:
        base = charger(fichier) if fichier else charger()
        st.success(f"{len(base)} indicateurs chargés")
    except Exception as e:
        st.error(f"CSV invalide : {e}")
        base = charger()
    # --- US10 : définitions simples des indicateurs --------------------------------------
    st.header("Comprendre les indicateurs")
    for nom, definition in DEFINITIONS.items():
        with st.expander(nom.capitalize()):
            st.write(definition)

st.caption("VERISOURCE")
st.title("Vérifiez les chiffres du débat 2027")

# --- US1 / US13 : saisie d'un texte ou de plusieurs extraits ----------------------------
st.write("Collez une déclaration, un extrait de débat, ou un post. "
         "Pour analyser plusieurs extraits à la suite, séparez-les par une ligne `---`.")
texte = st.text_area("Texte à vérifier", height=180,
                     placeholder="« Le chômage est à 7 % et la dette a baissé de 100 milliards… »")

# --- US9 : choix du thème ---------------------------------------------------------------
theme = THEMES[st.radio("Thème", list(THEMES), horizontal=True)]

if st.button("Vérifier", type="primary", use_container_width=True):
    if not texte.strip():
        st.error("Collez d’abord un texte à vérifier.")
        st.stop()

    extraits = [e for e in texte.split("\n---") if e.strip()]
    resultats = []
    with st.spinner("Analyse en cours…"):
        for e in extraits:
            resultats.append((e, analyser(e, base, theme)))

    for n, (extrait, verdicts) in enumerate(resultats, 1):
        if len(resultats) > 1:
            st.header(f"Extrait {n}")
        # --- US2 : liste des affirmations détectées ----------------------------------------
        st.subheader(f"{len(verdicts)} affirmation(s) chiffrée(s)")
        if not verdicts:
            st.info("Aucune affirmation chiffrée sur l’emploi, les prix ou la dette n’a été trouvée.")
        for i, v in enumerate(verdicts):
            with st.container(border=True):
                # --- US3 : verdict ; US5 : INCERTAIN quand l'outil n'est pas sûr -----------
                c = COULEURS[v.verdict]
                st.markdown(f"<span style='background:{c}22;color:{c};padding:3px 10px;"
                            f"border-radius:99px;font-weight:700;font-size:12px'>{v.verdict}</span>",
                            unsafe_allow_html=True)
                st.markdown(f"**« {v.affirmation.texte} »**")
                # --- US8 : explication courte ; US4 : chiffre officiel + source ----------
                st.write(v.explication)
                if v.alerte_periode:  # --- US12 : période différente
                    st.warning(v.alerte_periode)
                if v.indicateur:
                    st.markdown(f"Source : [{v.indicateur.source}]({v.indicateur.url})")
                # --- US11 : copier le verdict et sa source en un clic ----------------------
                with st.expander("Copier le verdict et la source"):
                    st.code(verdict_copiable(v), language=None)

    # --- US6 : télécharger le rapport de vérification ---------------------------------------
    if resultats:
        st.download_button("Télécharger le rapport (Markdown)", rapport_markdown(resultats),
                           file_name="rapport_verisource.md", mime="text/markdown",
                           use_container_width=True)

st.divider()
mode = "IA (LLM) + comparaison aux chiffres officiels" if llm.est_configure() else "règles (aucun LLM configuré)"
st.caption(f"Mode : {mode}. VeriSource vérifie des chiffres, pas des opinions. "
           "L’outil aide à juger, il ne remplace pas votre jugement.")
