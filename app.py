"""
Flask backend for Medical Note Classifier
"""

from flask import Flask, render_template, request, jsonify
from classifier import analyze_note

app = Flask(__name__)

# ── Sample clinical notes for demo ──────────────────────────────────────────
SAMPLE_NOTES = {
    "cardiac": (
        "Patient is a 67-year-old male presenting with chest pain and shortness of breath "
        "for the past 3 hours. History of hypertension and atrial fibrillation. "
        "On examination: tachycardia, edema in bilateral lower extremities, diaphoresis noted. "
        "ECG shows ST elevation. Started on aspirin and heparin. "
        "Echocardiogram ordered. Suspected myocardial infarction. "
        "Patient also reports palpitations and syncope episodes last week."
    ),
    "diabetes": (
        "55-year-old female with known diabetes mellitus type 2 and hypothyroidism. "
        "Presents with fatigue, weight loss, polyuria, and polydipsia for 2 weeks. "
        "Current medications include metformin, insulin, and levothyroxine. "
        "Blood glucose markedly elevated. HbA1c pending. "
        "Patient also complains of blurred vision and joint pain. "
        "Referred for ophthalmology consult and MRI of the knee."
    ),
    "neuro": (
        "72-year-old male brought in by family for confusion and altered mental status. "
        "History of Parkinson's disease and epilepsy. "
        "Witnessed seizure at home lasting approximately 2 minutes. "
        "Reports headache, dizziness, and tremor worsening over past month. "
        "CT scan of head ordered. Lumbar puncture performed to rule out meningitis. "
        "Currently on gabapentin and lorazepam. Neurology consulted."
    ),
    "sepsis": (
        "28-year-old female presenting with fever, chills, and diaphoresis. "
        "Suspected sepsis secondary to pneumonia. "
        "Chest X-ray confirms bilateral infiltrates. "
        "Started on vancomycin and ciprofloxacin. "
        "Patient reports cough, wheezing, and shortness of breath. "
        "Intubation considered if respiratory status deteriorates. "
        "Blood cultures drawn. ICU transfer pending."
    ),
}


@app.route("/")
def index():
    return render_template("index.html", sample_notes=SAMPLE_NOTES)


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    note_text = data.get("text", "")
    result = analyze_note(note_text)
    return jsonify(result)


@app.route("/sample/<key>")
def get_sample(key):
    note = SAMPLE_NOTES.get(key)
    if note:
        return jsonify({"text": note})
    return jsonify({"error": "Sample not found"}), 404


if __name__ == "__main__":
    app.run(debug=True, port=5000)
