"""Client LLM minimal, compatible avec toute API au format OpenAI
(OpenAI, Mistral, Groq, Ollama en local, etc.).

Configuration par variables d'environnement :
    VERISOURCE_LLM_URL    ex. https://api.mistral.ai/v1  ou  http://localhost:11434/v1 (Ollama)
    VERISOURCE_LLM_KEY    la clé API (vide pour Ollama)
    VERISOURCE_LLM_MODEL  ex. mistral-small-latest  ou  llama3.1
Sans ces variables, VeriSource fonctionne en mode "règles" (sans IA générative).
"""
import os

import requests


def est_configure():
    return bool(os.getenv("VERISOURCE_LLM_URL"))


def completer(prompt, temperature=0):
    url = os.environ["VERISOURCE_LLM_URL"].rstrip("/") + "/chat/completions"
    entetes = {"Content-Type": "application/json"}
    if os.getenv("VERISOURCE_LLM_KEY"):
        entetes["Authorization"] = "Bearer " + os.environ["VERISOURCE_LLM_KEY"]
    corps = {
        "model": os.getenv("VERISOURCE_LLM_MODEL", "mistral-small-latest"),
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
    }
    r = requests.post(url, json=corps, headers=entetes, timeout=60)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]
