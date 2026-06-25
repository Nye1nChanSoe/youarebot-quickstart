import os
import requests
from fastapi import FastAPI, HTTPException

from app.core.logging import app_logger
from app.models import (
    GetMessageRequestModel,
    GetMessageResponseModel,
    IncomingMessage,
    Prediction,
)

app = FastAPI()

CLASSIFIER_URL = os.getenv("CLASSIFIER_URL", "http://127.0.0.1:443/predict")


@app.post("/get_message", response_model=GetMessageResponseModel)
async def get_message(body: GetMessageRequestModel):
    app_logger.info(
        f"Received message dialog_id: {body.dialog_id}, last_msg_id: {body.last_message_id}"
    )

    return GetMessageResponseModel(
        new_msg_text=body.last_msg_text,
        dialog_id=body.dialog_id,
    )


@app.post("/predict", response_model=Prediction)
def predict(msg: IncomingMessage) -> Prediction:
    try:
        response = requests.post(
            CLASSIFIER_URL,
            json=msg.model_dump(mode="json"),
            timeout=60,
        )
        response.raise_for_status()
        return Prediction(**response.json())

    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Classifier service error: {exc}",
        )