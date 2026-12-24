"""Create or reset the owner's login from Render environment variables.

Set DJANGO_ADMIN_USERNAME and DJANGO_ADMIN_PASSWORD in Render > Environment, let the
site restart, log in, then delete DJANGO_ADMIN_PASSWORD again. The password never
lives in the code.
"""
import logging
import os

logger = logging.getLogger(__name__)


def ensure_admin():
    username = os.environ.get('DJANGO_ADMIN_USERNAME', '').strip()
    password = os.environ.get('DJANGO_ADMIN_PASSWORD', '')
    if not username or not password:
        return
    if len(password) < 10:
        logger.error("DJANGO_ADMIN_PASSWORD is too short (use at least 10 characters); login not changed.")
        return
    try:
        from django.contrib.auth import get_user_model
        from django.contrib.auth.password_validation import validate_password
        from django.core.exceptions import ValidationError
        User = get_user_model()
        try:
            validate_password(password, User(username=username))
        except ValidationError as exc:
            logger.error("DJANGO_ADMIN_PASSWORD is too weak (%s); login not changed.", ' '.join(exc.messages))
            return
        user, created = User.objects.get_or_create(username=username)
        if not created and user.check_password(password) and user.is_superuser:
            return  # already set, nothing to do
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.set_password(password)
        user.save()
        logger.warning("Owner login %s for user '%s'.", "created" if created else "password reset", username)
    except Exception:
        logger.exception("Could not create or reset the owner login")
