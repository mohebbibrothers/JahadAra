"""Main URL configuration for JahadAra."""

from __future__ import annotations

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

from apps.core.metrics_views import PrometheusMetricsView

urlpatterns = [
    path("", RedirectView.as_view(url="/api/docs/", permanent=False), name="home"),
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("api/v1/health/", include(("apps.core.health.urls", "health"), namespace="health")),
    path("api/v1/metrics/", PrometheusMetricsView.as_view(), name="prometheus-metrics"),
    path("api/v1/auth/", include(("apps.authentication.urls", "authentication"), namespace="authentication")),
    path("api/v1/audit-logs/", include(("apps.audit_logs.urls", "audit_logs"), namespace="audit_logs")),
    path("api/v1/notifications/", include(("apps.notifications.urls", "notifications"), namespace="notifications")),
    path("api/v1/madadkar/", include(("apps.madadkar.urls", "madadkar"), namespace="madadkar")),
    path("api/v1/support/", include(("apps.support_desk.urls", "support_desk"), namespace="support_desk")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
