from pathlib import Path
import joblib

MODEL_PATH = Path(__file__).parent / "artifacts" / "tfidf_logreg_bot_detector.joblib"

_model = joblib.load(MODEL_PATH)


def predict_bot_probability(text: str) -> float:
    probability = _model.predict_proba([text])[0][1]
    return float(probability)