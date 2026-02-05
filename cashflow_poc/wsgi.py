"""
WSGI config for cashflow_poc project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cashflow_poc.settings')

application = get_wsgi_application()
