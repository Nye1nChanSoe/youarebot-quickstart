import os
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="YouAreBot Orchestrator")

CLASSIFIER_URL = os.getenv("CLASSIFIER_URL", "http://classifier:8000/predict")
LLM_URL = os.getenv("LLM_URL", "http://llm:11434/v1/chat/completions")
LLM_MODEL = os.getenv("LLM_MODEL", "tinyllama")


class PredictRequest(BaseModel):
    text: str
    message_id: str | None = None
    dialog_id: str | None = None
    participant_index: int | None = None


class MessageRequest(BaseModel):
    message: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "orchestrator"}


@app.post("/predict")
def predict(payload: PredictRequest):
    try:
        response = requests.post(
            CLASSIFIER_URL,
            json=payload.model_dump(),
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Classifier service error: {exc}",
        )


@app.post("/get_message")
def get_message(payload: MessageRequest):
    try:
        response = requests.post(
            LLM_URL,
            json={
                "model": LLM_MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": payload.message,
                    }
                ],
                "stream": False,
            },
            timeout=120,
        )
        response.raise_for_status()

        data = response.json()

        return {
            "message": data["choices"][0]["message"]["content"]
        }

    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"LLM service error: {exc}",
        )
    except (KeyError, IndexError) as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Unexpected LLM response format: {exc}",
        )