"""
WSGI config for portfolio_site project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio_site.settings')

application = get_wsgi_application()

# Owner login reset from Render environment variables (see core/admin_bootstrap.py).
from core.admin_bootstrap import ensure_admin  # noqa: E402

ensure_admin()
