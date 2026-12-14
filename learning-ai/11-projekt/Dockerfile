# Kétlépcsős építés: az első lépcső kereket (wheel) készít a csomagból,
# a második csak a kiszolgáláshoz szükséges függőségeket telepíti, PyTorch nélkül.
# Építés a 11-projekt mappából, a "make export" után: docker build -t babfelismero:1.0.0 .

FROM python:3.14-slim AS epito
WORKDIR /src
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip wheel --no-cache-dir --no-deps -w /kerekek .

FROM python:3.14-slim
RUN useradd --create-home --uid 10001 szolgaltatas
COPY --from=epito /kerekek /kerekek
RUN pip install --no-cache-dir /kerekek/*.whl && rm -rf /kerekek
COPY kimenet/modell.onnx kimenet/modell.json /app/modell/
ENV MODELL_MAPPA=/app/modell
USER szolgaltatas
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"
CMD ["uvicorn", "babfelismero.api:app", "--host", "0.0.0.0", "--port", "8000"]
