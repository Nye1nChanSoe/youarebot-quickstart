import os
import requests
from fastapi import FastAPI, HTTPException

from app.core.logging import app_logger
from app.models import GetMessageRequestModel, GetMessageResponseModel

app = FastAPI()

LLM_URL = os.getenv("LLM_URL", "http://localhost:11434/api/chat")
LLM_MODEL = os.getenv("LLM_MODEL", "tinyllama")


@app.post("/get_message", response_model=GetMessageResponseModel)
async def get_message(body: GetMessageRequestModel):
    try:
        response = requests.post(
            LLM_URL,
            json={
                "model": LLM_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a helpful, concise chatbot.",
                    },
                    {
                        "role": "user",
                        "content": body.last_msg_text,
                    },
                ],
                "stream": False,
            },
            timeout=120,
        )
        response.raise_for_status()
        data = response.json()

        reply = data["message"]["content"]

    except Exception as exc:
        app_logger.exception("LLM request failed")
        raise HTTPException(status_code=502, detail=f"LLM error: {exc}")

    return GetMessageResponseModel(
        new_msg_text=reply,
        dialog_id=body.dialog_id,
    )