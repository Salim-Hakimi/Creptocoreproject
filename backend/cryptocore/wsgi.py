"""
WSGI config for cryptocore project.
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cryptocore.settings')

application = get_wsgi_application()

