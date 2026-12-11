import os

# Tests need no real secret; DATABASE_URL still comes from .env / environment.
os.environ.setdefault("SECRET_KEY", "test-only-not-secret")

from .base import *  # noqa: E402, F403

DEBUG = False
ALLOWED_HOSTS = [".localhost", "testserver"]
BASE_DOMAIN = "localhost"
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
CELERY_TASK_ALWAYS_EAGER = True
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
