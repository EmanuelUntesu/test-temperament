FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATA_DIR=/app/data

# Police DejaVu pour le PDF (accents roumains)
RUN apt-get update \
    && apt-get install -y --no-install-recommends fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Fichiers statiques préparés au build (les traductions .mo sont dans le dépôt)
RUN SECRET_KEY=build python manage.py collectstatic --noinput

# On ne tourne pas en root
RUN useradd --create-home appuser && mkdir -p /app/data && chown -R appuser /app/data
USER appuser

EXPOSE 8000
VOLUME ["/app/data"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/sante/')"

CMD ["sh", "-c", "python manage.py migrate --noinput && gunicorn test_temperament.wsgi:application --bind 0.0.0.0:8000 --workers 3 --access-logfile -"]
