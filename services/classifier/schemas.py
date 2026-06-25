from pydantic import BaseModel


class PredictRequest(BaseModel):
    text: str
    message_id: str | None = None
    dialog_id: str | None = None
    participant_index: int | None = None