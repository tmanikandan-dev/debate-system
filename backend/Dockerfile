# Backend Dockerfile — FastAPI + LangGraph
FROM python:3.11-slim

WORKDIR /app

# Install dependencies first (better layer caching).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the backend source.
COPY . .

EXPOSE 8000

# Start the API server.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
