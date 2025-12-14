
FROM python:3.11-slim

WORKDIR /app

COPY ../../requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Pre-download NLTK resources at build time (optional); also download at runtime if missing
RUN python -c "import nltk; nltk.download('vader_lexicon')"

COPY main.py /app/main.py
COPY ../../config /app/config

EXPOSE 8001

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
