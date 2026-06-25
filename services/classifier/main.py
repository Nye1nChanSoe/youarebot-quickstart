import uuid
from fastapi import FastAPI

from services.classifier.schemas import PredictRequest
from services.classifier.model_inference import predict_bot_probability

app = FastAPI(title="YouAreBot Classifier Service")


@app.get("/health")
def health():
    return {"status": "ok", "service": "classifier"}


@app.post("/predict")
def predict(payload: PredictRequest):
    probability = predict_bot_probability(payload.text)

    return {
        "id": str(uuid.uuid4()),
        "message_id": payload.message_id or str(uuid.uuid4()),
        "dialog_id": payload.dialog_id or str(uuid.uuid4()),
        "participant_index": payload.participant_index or 0,
        "is_bot_probability": probability,
    }