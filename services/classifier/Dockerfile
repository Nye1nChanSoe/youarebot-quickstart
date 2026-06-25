FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir fastapi uvicorn scikit-learn joblib pydantic

COPY services/classifier ./services/classifier

CMD ["uvicorn", "services.classifier.main:app", "--host", "0.0.0.0", "--port", "8000"]