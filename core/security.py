"""Small security helpers shared by the site: real client IP and cache-based rate limits."""
import time

from django.core.cache import cache


def client_ip(request):
    """Best-effort real visitor IP.

    Render's proxy appends the address it actually saw to X-Forwarded-For, so the LAST
    entry is the trustworthy one; earlier entries can be typed in by the visitor.
    """
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if forwarded:
        parts = [p.strip() for p in forwarded.split(',') if p.strip()]
        if parts:
            return parts[-1][:64]
    return request.META.get('REMOTE_ADDR', '')[:64]


def hit_limit(key, limit, window_seconds):
    """Count one hit for `key`. Returns True when the key is over `limit` in the window.

    Uses the cache, so clearing cookies doesn't reset it (unlike session-based limits).
    """
    bucket = int(time.time() // window_seconds)
    full_key = f"rl:{key}:{bucket}"
    try:
        added = cache.add(full_key, 1, window_seconds + 5)
        count = 1 if added else cache.incr(full_key)
    except Exception:
        return False  # never break the site because the cache hiccuped
    return count > limit


def ip_limited(request, scope, limit, window_seconds):
    return hit_limit(f"{scope}:{client_ip(request)}", limit, window_seconds)
