import streamlit as st

st.set_page_config(page_title="VeriSource")

st.title("VeriSource")

st.write("Vérification des affirmations chiffrées du débat politique.")

texte = st.text_area("Saisissez une déclaration politique")

if st.button("Vérifier"):
    if texte.strip():
        st.write("Déclaration reçue :", texte)
    else:
        st.warning("Veuillez saisir une déclaration.")