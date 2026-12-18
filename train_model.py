"""
Run this ONE time:  python train_model.py
It creates a practice dataset, trains a Random Forest model,
and saves it to model/model.pkl
NOTE: The dataset is a small learning example, NOT real medical data.
"""
import pickle
import random
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# disease -> (speciality, main symptoms)
DISEASES = {
    "Common Cold / Flu":   ("General Physician",  ["fever", "cough", "runny_nose", "sore_throat", "headache", "body_pain", "fatigue"]),
    "Dengue / Viral Fever": ("General Physician", ["high_fever", "body_pain", "headache", "rash", "vomiting", "fatigue", "joint_pain"]),
    "Migraine":            ("Neurologist",        ["severe_headache", "nausea", "light_sensitivity", "vomiting", "dizziness"]),
    "Heart Problem":       ("Cardiologist",       ["chest_pain", "breathlessness", "sweating", "dizziness", "fatigue", "palpitations"]),
    "Asthma / Lung Issue": ("Pulmonologist",      ["breathlessness", "wheezing", "cough", "chest_tightness", "fatigue"]),
    "Diabetes":            ("Endocrinologist",    ["frequent_urination", "excess_thirst", "weight_loss", "fatigue", "blurred_vision", "hunger"]),
    "Skin Allergy":        ("Dermatologist",      ["itching", "rash", "skin_redness", "dry_skin", "swelling"]),
    "Gastritis / Stomach": ("Gastroenterologist", ["stomach_pain", "nausea", "vomiting", "acidity", "bloating", "loss_of_appetite"]),
    "Arthritis / Bone":    ("Orthopedic",         ["joint_pain", "swelling", "stiffness", "back_pain", "difficulty_walking"]),
    "Urinary Infection":   ("Urologist",          ["burning_urination", "frequent_urination", "lower_abdomen_pain", "fever", "blood_in_urine"]),
}

ALL_SYMPTOMS = sorted({s for _, syms in DISEASES.values() for s in syms})


def make_dataset(samples_per_disease=300):
    rows = []
    for disease, (_, main) in DISEASES.items():
        for _ in range(samples_per_disease):
            row = {}
            for s in ALL_SYMPTOMS:
                # main symptoms appear often, other symptoms appear rarely (noise)
                chance = 0.75 if s in main else 0.04
                row[s] = 1 if random.random() < chance else 0
            row["disease"] = disease
            rows.append(row)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    random.seed(42)
    df = make_dataset()
    X = df[ALL_SYMPTOMS]
    y = df["disease"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestClassifier(n_estimators=150, random_state=42)
    model.fit(X_train, y_train)

    print("Accuracy on test data:", round(accuracy_score(y_test, model.predict(X_test)) * 100, 2), "%")

    bundle = {
        "model": model,
        "symptoms": ALL_SYMPTOMS,
        "speciality_map": {d: v[0] for d, v in DISEASES.items()},
    }
    with open("model/model.pkl", "wb") as f:
        pickle.dump(bundle, f)
    print("Model saved to model/model.pkl")
