# Imagen del webhook (diario-servidor). Base fijada por digest: python 3.12.16-slim (comprobado 3 dic 2026).
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --create-home --uid 10001 diario
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir . && rm -rf /root/.cache

USER diario
VOLUME /datos
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/salud', timeout=4).status == 200 else 1)"
# En el contenedor escucha en 0.0.0.0; hacia fuera solo se expone a través de Caddy (HTTPS).
CMD ["diario-servidor", "--host", "0.0.0.0", "--puerto", "8080", \
     "--db", "/datos/atesve.sqlite", "--catalogo", "/datos/catalogo.csv", "--config", "/datos/config.toml"]
