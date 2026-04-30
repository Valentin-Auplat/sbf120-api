# app/classifier.py
import re
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import joblib

vectorizer = joblib.load(os.path.join(os.path.dirname(__file__), 'models/vectorizer.pkl'))
clf = joblib.load(os.path.join(os.path.dirname(__file__), 'models/classifier.pkl'))

TYPES_VALIDES = ["narratif", "financier", "legal", "sommaire", "autre"]


def scorer_chunk(texte: str) -> dict:
    texte_lower = texte.lower()
    mots = texte_lower.split()
    nb_mots = max(len(mots), 1)
    lignes = texte.strip().split("\n")
    nb_lignes = max(len(lignes), 1)
    nb_phrases = max(texte.count("."), 1)

    # --- SOMMAIRE ---
    mots_par_ligne = nb_mots / nb_lignes
    marqueurs_liste = ["•", "-", "·", "…", "...."]
    score_sommaire = 0
    if mots_par_ligne < 8:
        score_sommaire += 2
    score_sommaire += sum(texte.count(m) for m in marqueurs_liste) / nb_lignes

    # --- LEGAL ---
    termes_legal = [
        "conformément", "aux termes de", "obligations", "réglementation",
        "disposition", "directive", "pursuant", "whereas", "herein",
        "notwithstanding", "liability", "covenant", "indemnification",
        "en vertu de", "stipule", "clause"
    ]
    score_legal = sum(texte_lower.count(t) for t in termes_legal) / nb_mots * 100

    # --- FINANCIER ---
    termes_financier = [
        "ebitda", "chiffre d'affaires", "résultat", "dividende",
        "revenue", "earnings", "operating income", "cash flow",
        "bénéfice", "marge", "guidance"
    ]
    score_financier = sum(texte_lower.count(t) for t in termes_financier) / nb_mots * 100
    nb_chiffres = len(re.findall(r'\d+[.,]?\d*\s*%?', texte))
    score_financier += nb_chiffres / nb_mots * 100

    # --- NARRATIF ---
    termes_narratif = [
        "stratégie", "ambition", "objectif", "clients", "innovation",
        "croissance", "développement", "engagement", "perspectives",
        "strategy", "growth", "commitment", "outlook", "customers",
        "leadership", "transformation", "performance"
    ]
    score_narratif = sum(texte_lower.count(t) for t in termes_narratif) / nb_mots * 100
    longueur_moyenne_phrase = nb_mots / nb_phrases
    if longueur_moyenne_phrase > 15:
        score_narratif += 1

    return {
        "sommaire": round(score_sommaire, 3),
        "legal": round(score_legal, 3),
        "financier": round(score_financier, 3),
        "narratif": round(score_narratif, 3),
    }


def classifier_chunk(texte: str) -> tuple[str, dict]:    
    X = vectorizer.transform([texte]) #On n'utilise surtout pas fit_transform parce qu'on a déjà fit dans train_classifier donc on a déjà notre vocabulaire et les indices.
    type_predit = clf.predict(X)[0] #On peut appeler le modèle comme on veut : c'est de toute façon best_clf qui a été enregistré dans le fichier en .pkl
    return type_predit, {} #Parce qu'on retourne toujours un tuple pour rester compatible avec extract_and_index