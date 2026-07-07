# =====================================================
# Dockerfile — AI Diabetes Risk Prediction System
# =====================================================
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (better Docker layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Train model on container build (generates best_model.pkl)
RUN python models/ml_pipeline.py || true

EXPOSE 8501

# Explicitly run app.py — never let Streamlit guess the entry point
CMD ["streamlit", "run", "app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]
