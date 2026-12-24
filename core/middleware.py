import hashlib
import logging
from urllib.parse import urlparse

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)

SKIP_PREFIXES = ('/admin', '/dashboard', '/static', '/media', '/api', '/robots.txt', '/sitemap.xml', '/favicon')
BOT_WORDS = ('bot', 'crawl', 'spider', 'slurp', 'curl', 'wget', 'python', 'headless', 'preview', 'monitor', 'uptime')


from .security import client_ip as _client_ip


class VisitorTrackingMiddleware:
    """Counts real page views on the public site. Never breaks a request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            self._record(request, response)
        except Exception:
            logger.exception("Visitor tracking failed")
        return response

    def _record(self, request, response):
        if request.method != 'GET' or response.status_code != 200:
            return
        if not response.get('Content-Type', '').startswith('text/html'):
            return
        if request.path.startswith(SKIP_PREFIXES):
            return
        user = getattr(request, 'user', None)
        if user is not None and user.is_authenticated and user.is_staff:
            return  # don't count the owner's own visits
        agent = request.META.get('HTTP_USER_AGENT', '')[:300]
        low = agent.lower()
        if not agent or any(w in low for w in BOT_WORDS):
            return

        from .models import PageView

        today = timezone.localdate().isoformat()
        raw = f"{settings.SECRET_KEY}|{today}|{_client_ip(request)}|{agent}"
        visitor = hashlib.sha256(raw.encode()).hexdigest()[:32]

        ref_host = urlparse(request.META.get('HTTP_REFERER', '')).netloc.lower()[:200]
        if ref_host == request.get_host().lower():
            ref_host = ''
        device = 'mobile' if any(w in low for w in ('mobile', 'android', 'iphone')) else 'desktop'

        PageView.objects.create(path=request.path[:300], referrer=ref_host, device=device, visitor=visitor)


class SecurityHeadersMiddleware:
    """Extra browser protections that don't change how the site looks or works."""

    CSP = "; ".join([
        "frame-ancestors 'none'",   # nobody can show the site inside their own page
        "base-uri 'self'",
        "object-src 'none'",
        "form-action 'self' https://wa.me https://api.whatsapp.com mailto:",
        "upgrade-insecure-requests",
    ])
    PERMISSIONS = "camera=(), microphone=(), geolocation=(), payment=(), usb=()"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault('Content-Security-Policy', self.CSP)
        response.setdefault('Permissions-Policy', self.PERMISSIONS)
        if request.path.startswith(('/dashboard', '/admin', '/api')):
            response['Cache-Control'] = 'no-store'
            response['X-Robots-Tag'] = 'noindex, nofollow'
        return response
