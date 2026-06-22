"""
Development environment overrides for JahadAra project.

این فایل فقط overrideهای مختص محیط توسعه را روی base.py اعمال می‌کند.
هیچ منطق business یا تنظیمات production-grade در اینجا قرار نمی‌گیرد.
"""

from .base import *

# ─── Debug ──────────────────────────────────────────────
DEBUG = True

# ─── REST Framework ─────────────────────────────────────
# اضافه کردن BrowsableAPIRenderer برای دیدن آسان API در مرورگر.
REST_FRAMEWORK = REST_FRAMEWORK.copy()
REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = (
    "rest_framework.renderers.JSONRenderer",
    "rest_framework.renderers.BrowsableAPIRenderer",
)

# ─── Logging level overrides ────────────────────────────
LOGGING["loggers"]["apps.core.cache"]["level"] = "DEBUG"

# برای دیدن SQL query ها (پرفشار — فقط در صورت نیاز فعال کن):
# LOGGING["loggers"]["django.db.backends"] = {
#     "handlers": ["console"],
#     "level": "DEBUG",
#     "propagate": False,
# }
