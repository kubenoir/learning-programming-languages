# A babnövény-felismerő szolgáltatás konténerképe.
# Építés a learning-ai mappából (a 09. lépés után):
#   docker build -f 10-kiszolgalas/Dockerfile -t babfelismero:1.0 .
FROM python:3.14-slim

# Ne fusson rootként a szolgáltatás
RUN useradd --create-home --uid 10001 szolgaltatas
WORKDIR /app

COPY 10-kiszolgalas/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY 10-kiszolgalas/app.py .
COPY 09-exportalas-onnx/bab.onnx 09-exportalas-onnx/bab.json /app/modell/

ENV MODELL_MAPPA=/app/modell
USER szolgaltatas
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
