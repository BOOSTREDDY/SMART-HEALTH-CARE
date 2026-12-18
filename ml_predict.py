"""Loads the trained model and predicts disease from symptoms."""
import pickle

with open("model/model.pkl", "rb") as f:
    _bundle = pickle.load(f)

MODEL = _bundle["model"]
SYMPTOMS = _bundle["symptoms"]
SPECIALITY_MAP = _bundle["speciality_map"]


def pretty(symptom):
    """'high_fever' -> 'High fever'"""
    return symptom.replace("_", " ").capitalize()


def predict_diseases(selected_symptoms, top_n=3):
    """Returns a list of dicts: disease, speciality, confidence (%)."""
    vector = [[1 if s in selected_symptoms else 0 for s in SYMPTOMS]]
    probabilities = MODEL.predict_proba(vector)[0]
    ranked = sorted(zip(MODEL.classes_, probabilities), key=lambda x: x[1], reverse=True)

    results = []
    for disease, prob in ranked[:top_n]:
        results.append({
            "disease": disease,
            "speciality": SPECIALITY_MAP[disease],
            "confidence": round(prob * 100, 1),
        })
    return results
