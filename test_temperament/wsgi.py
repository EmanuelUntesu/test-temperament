"""Point d'entrée WSGI, utilisé par Gunicorn."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "test_temperament.settings")

application = get_wsgi_application()
