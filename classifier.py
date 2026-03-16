"""
Medical Note Classifier
NLP pipeline for Named Entity Recognition (NER) and phenotype classification
Inspired by Vanderbilt's clinical NLP research on MIMIC-III style EHR data
"""

import re
from typing import Dict, List, Tuple

# ── Medical entity dictionaries (MIMIC-III inspired vocabulary) ──────────────

SYMPTOMS = {
    "chest pain", "shortness of breath", "dyspnea", "fatigue", "nausea",
    "vomiting", "headache", "dizziness", "fever", "chills", "cough",
    "wheezing", "palpitations", "syncope", "edema", "diaphoresis",
    "tachycardia", "bradycardia", "hypertension", "hypotension",
    "abdominal pain", "back pain", "joint pain", "muscle weakness",
    "confusion", "altered mental status", "seizure", "tremor",
    "weight loss", "weight gain", "anorexia", "insomnia", "anxiety",
    "depression", "pallor", "jaundice", "hematuria", "dysuria",
    "polyuria", "polydipsia", "blurred vision", "tinnitus", "vertigo",
}

CONDITIONS = {
    "diabetes mellitus", "hypertension", "heart failure", "atrial fibrillation",
    "myocardial infarction", "stroke", "copd", "asthma", "pneumonia",
    "sepsis", "acute kidney injury", "chronic kidney disease", "cirrhosis",
    "hepatitis", "anemia", "leukemia", "lymphoma", "breast cancer",
    "lung cancer", "colon cancer", "hypothyroidism", "hyperthyroidism",
    "osteoporosis", "rheumatoid arthritis", "lupus", "multiple sclerosis",
    "parkinson's disease", "alzheimer's disease", "epilepsy", "migraine",
    "deep vein thrombosis", "pulmonary embolism", "aortic stenosis",
    "mitral regurgitation", "endocarditis", "pericarditis", "pancreatitis",
    "appendicitis", "cholecystitis", "diverticulitis", "crohn's disease",
    "ulcerative colitis", "gerd", "peptic ulcer", "celiac disease",
}

MEDICATIONS = {
    "aspirin", "metformin", "lisinopril", "atorvastatin", "metoprolol",
    "amlodipine", "omeprazole", "levothyroxine", "albuterol", "warfarin",
    "heparin", "insulin", "prednisone", "amoxicillin", "azithromycin",
    "ciprofloxacin", "vancomycin", "furosemide", "spironolactone",
    "hydrochlorothiazide", "losartan", "clopidogrel", "simvastatin",
    "gabapentin", "sertraline", "fluoxetine", "lorazepam", "morphine",
    "oxycodone", "acetaminophen", "ibuprofen", "naproxen", "dexamethasone",
}

PROCEDURES = {
    "ecg", "electrocardiogram", "echocardiogram", "chest x-ray", "ct scan",
    "mri", "ultrasound", "colonoscopy", "endoscopy", "biopsy",
    "intubation", "mechanical ventilation", "dialysis", "chemotherapy",
    "radiation therapy", "surgery", "catheterization", "angioplasty",
    "bypass surgery", "appendectomy", "cholecystectomy", "blood transfusion",
    "lumbar puncture", "bronchoscopy", "thoracentesis", "paracentesis",
}

# ── Phenotype classification rules ──────────────────────────────────────────

PHENOTYPE_RULES = {
    "Cardiovascular": {
        "conditions": {"heart failure", "myocardial infarction", "atrial fibrillation",
                       "hypertension", "aortic stenosis", "mitral regurgitation",
                       "endocarditis", "pericarditis", "deep vein thrombosis",
                       "pulmonary embolism"},
        "symptoms": {"chest pain", "palpitations", "syncope", "edema",
                     "tachycardia", "bradycardia", "diaphoresis"},
        "color": "#ef4444",
    },
    "Respiratory": {
        "conditions": {"copd", "asthma", "pneumonia"},
        "symptoms": {"shortness of breath", "dyspnea", "cough", "wheezing"},
        "color": "#3b82f6",
    },
    "Neurological": {
        "conditions": {"stroke", "epilepsy", "migraine", "multiple sclerosis",
                       "parkinson's disease", "alzheimer's disease"},
        "symptoms": {"headache", "dizziness", "confusion", "altered mental status",
                     "seizure", "tremor", "blurred vision", "tinnitus", "vertigo"},
        "color": "#8b5cf6",
    },
    "Endocrine/Metabolic": {
        "conditions": {"diabetes mellitus", "hypothyroidism", "hyperthyroidism",
                       "osteoporosis"},
        "symptoms": {"weight loss", "weight gain", "polyuria", "polydipsia",
                     "fatigue", "anorexia"},
        "color": "#f59e0b",
    },
    "Gastrointestinal": {
        "conditions": {"cirrhosis", "hepatitis", "pancreatitis", "appendicitis",
                       "cholecystitis", "diverticulitis", "crohn's disease",
                       "ulcerative colitis", "gerd", "peptic ulcer", "celiac disease"},
        "symptoms": {"abdominal pain", "nausea", "vomiting", "jaundice"},
        "color": "#10b981",
    },
    "Oncology": {
        "conditions": {"leukemia", "lymphoma", "breast cancer", "lung cancer",
                       "colon cancer"},
        "symptoms": {"weight loss", "fatigue", "pallor", "anorexia"},
        "color": "#ec4899",
    },
    "Renal": {
        "conditions": {"acute kidney injury", "chronic kidney disease"},
        "symptoms": {"edema", "hematuria", "dysuria", "polyuria"},
        "color": "#06b6d4",
    },
    "Infectious": {
        "conditions": {"sepsis", "pneumonia", "hepatitis"},
        "symptoms": {"fever", "chills", "diaphoresis", "fatigue"},
        "color": "#84cc16",
    },
    "Psychiatric": {
        "conditions": set(),
        "symptoms": {"anxiety", "depression", "insomnia", "confusion",
                     "altered mental status"},
        "color": "#f97316",
    },
    "Musculoskeletal": {
        "conditions": {"rheumatoid arthritis", "lupus", "osteoporosis"},
        "symptoms": {"joint pain", "back pain", "muscle weakness"},
        "color": "#a78bfa",
    },
}


def normalize(text: str) -> str:
    return text.lower().strip()


def extract_entities(text: str) -> Dict[str, List[str]]:
    """Rule-based NER: extract medical entities from clinical note text."""
    lower = normalize(text)
    found = {"symptoms": [], "conditions": [], "medications": [], "procedures": []}

    for sym in SYMPTOMS:
        if re.search(r'\b' + re.escape(sym) + r'\b', lower):
            found["symptoms"].append(sym)

    for cond in CONDITIONS:
        if re.search(r'\b' + re.escape(cond) + r'\b', lower):
            found["conditions"].append(cond)

    for med in MEDICATIONS:
        if re.search(r'\b' + re.escape(med) + r'\b', lower):
            found["medications"].append(med)

    for proc in PROCEDURES:
        if re.search(r'\b' + re.escape(proc) + r'\b', lower):
            found["procedures"].append(proc)

    return found


def classify_phenotypes(entities: Dict[str, List[str]]) -> List[Dict]:
    """Score and rank phenotype categories based on matched entities."""
    sym_set = set(entities["symptoms"])
    cond_set = set(entities["conditions"])
    scores = []

    for phenotype, rules in PHENOTYPE_RULES.items():
        sym_hits = sym_set & rules["symptoms"]
        cond_hits = cond_set & rules["conditions"]
        score = len(sym_hits) * 1 + len(cond_hits) * 2  # conditions weighted higher
        if score > 0:
            confidence = min(round((score / (len(rules["symptoms"]) + len(rules["conditions"]) * 2)) * 100, 1), 99.9)
            scores.append({
                "phenotype": phenotype,
                "score": score,
                "confidence": confidence,
                "matched_symptoms": sorted(sym_hits),
                "matched_conditions": sorted(cond_hits),
                "color": rules["color"],
            })

    scores.sort(key=lambda x: x["score"], reverse=True)
    return scores


def highlight_entities(text: str, entities: Dict[str, List[str]]) -> str:
    """Return HTML with entity spans highlighted by category."""
    result = text
    # Order matters: longer phrases first to avoid partial replacements
    all_entities = (
        [(e, "symptom") for e in sorted(entities["symptoms"], key=len, reverse=True)] +
        [(e, "condition") for e in sorted(entities["conditions"], key=len, reverse=True)] +
        [(e, "medication") for e in sorted(entities["medications"], key=len, reverse=True)] +
        [(e, "procedure") for e in sorted(entities["procedures"], key=len, reverse=True)]
    )

    for entity, etype in all_entities:
        pattern = re.compile(r'\b' + re.escape(entity) + r'\b', re.IGNORECASE)
        result = pattern.sub(
            f'<mark class="ent-{etype}" title="{etype}">{entity}</mark>',
            result
        )
    return result


def analyze_note(text: str) -> Dict:
    """Full pipeline: NER → phenotype classification → highlighted text."""
    if not text or not text.strip():
        return {"error": "Empty note provided."}

    entities = extract_entities(text)
    phenotypes = classify_phenotypes(entities)
    highlighted = highlight_entities(text, entities)

    total_entities = sum(len(v) for v in entities.values())

    return {
        "entities": entities,
        "phenotypes": phenotypes,
        "highlighted_text": highlighted,
        "stats": {
            "total_entities": total_entities,
            "symptoms_found": len(entities["symptoms"]),
            "conditions_found": len(entities["conditions"]),
            "medications_found": len(entities["medications"]),
            "procedures_found": len(entities["procedures"]),
            "phenotypes_detected": len(phenotypes),
        }
    }
