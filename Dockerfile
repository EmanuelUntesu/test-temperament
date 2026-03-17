
FROM python:3.13-slim


WORKDIR /app


ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1


COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt


RUN mkdir -p /app/data && chmod 755 /app/data
COPY . /app/


EXPOSE 8000


CMD ["sh", "-c", "python manage.py migrate && gunicorn --bind 0.0.0.0:8000 test_temperament.wsgi:application"]