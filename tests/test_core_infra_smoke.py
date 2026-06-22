"""Focused coverage for JahadAra shared core infrastructure."""

from __future__ import annotations

from io import StringIO
from types import SimpleNamespace

import pytest
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.mail import EmailMessage
from django.test import override_settings
from rest_framework.test import APIRequestFactory

from apps.core.cache import (
    cache_delete,
    cache_delete_namespace,
    cache_get_or_set,
    get_namespace_version,
    make_cache_key,
)
from apps.core.email_backends import ReadableConsoleEmailBackend
from apps.core.file_security import (
    ExtensionBlocklistScanner,
    NoopFileScanner,
    validate_uploaded_file_security,
)
from apps.core.observability import initialize_opentelemetry, initialize_sentry
from apps.core.permissions import IsAdmin, IsOwner, IsSuperAdmin
from apps.core.provider_readiness import get_provider_readiness_summary
from tests.factories.auth import AdminUserFactory, UserFactory

pytestmark = pytest.mark.django_db


def test_cache_helpers_cover_hit_miss_delete_and_namespace_version() -> None:
    """Cache helper contract should support stable keys, miss/hit and namespace invalidation."""
    cache.clear()
    key = make_cache_key("jahadara:test", "short")
    long_key = make_cache_key("jahadara:test", "x" * 300)
    calls = {"count": 0}

    def factory() -> dict[str, int]:
        calls["count"] += 1
        return {"value": 1}

    assert key.startswith("jahadara:jahadara:test")
    assert ":hashed:" in long_key
    assert cache_get_or_set(key, factory, timeout=60) == {"value": 1}
    assert cache_get_or_set(key, factory, timeout=60) == {"value": 1}
    assert calls["count"] == 1

    assert get_namespace_version("jahadara:test") == 1
    cache_delete_namespace("jahadara:test")
    assert get_namespace_version("jahadara:test") >= 1
    cache_delete(key)
    assert cache.get(key) is None


def test_readable_console_email_backend_decodes_plain_and_multipart_email() -> None:
    """Readable console backend should print decoded subject/body for local OTP debugging."""
    stream = StringIO()
    backend = ReadableConsoleEmailBackend(stream=stream)
    message = EmailMessage(
        subject="کد ورود",
        body="سلام؛ کد شما 123456 است.",
        from_email="no-reply@example.com",
        to=["user@example.com"],
    )

    backend.write_message(message)
    output = stream.getvalue()

    assert "Readable email preview" in output
    assert "کد ورود" in output
    assert "123456" in output


def test_file_security_scanners_block_dangerous_extensions() -> None:
    """File security abstraction should block executable uploads and allow clean files."""
    clean_file = SimpleNamespace(name="receipt.pdf")
    bad_file = SimpleNamespace(name="payload.exe")

    assert NoopFileScanner().scan(bad_file).clean is True
    assert ExtensionBlocklistScanner().scan(clean_file).clean is True
    assert ExtensionBlocklistScanner().scan(bad_file).clean is False

    validate_uploaded_file_security(clean_file)
    with pytest.raises(ValidationError):
        validate_uploaded_file_security(bad_file)


def test_core_permissions_cover_admin_superadmin_and_owner_paths() -> None:
    """Shared permissions should enforce staff/superuser/ownership boundaries."""
    factory = APIRequestFactory()
    request = factory.get("/")
    user = UserFactory()
    admin = AdminUserFactory(is_superuser=True)

    request.user = user
    assert IsAdmin().has_permission(request, None) is False
    assert IsSuperAdmin().has_permission(request, None) is False
    assert IsOwner().has_object_permission(request, None, SimpleNamespace(user=user)) is True
    assert IsOwner().has_object_permission(request, None, SimpleNamespace(created_by=admin)) is False
    assert IsOwner().has_object_permission(request, None, SimpleNamespace()) is False

    request.user = admin
    assert IsAdmin().has_permission(request, None) is True
    assert IsSuperAdmin().has_permission(request, None) is True


@override_settings(
    DEBUG=True,
    EMAIL_BACKEND="apps.core.email_backends.ReadableConsoleEmailBackend",
    OTP_SMS_PROVIDER="console",
    MADADKAR_PAYMENT_PROVIDER="sandbox",
)
def test_provider_readiness_summary_reports_development_modes() -> None:
    """Provider readiness should document dev/sandbox modes without network calls."""
    summary = get_provider_readiness_summary()

    assert summary["email"]["mode"] == "console"
    assert summary["sms"]["mode"] == "console"
    assert summary["payment"]["mode"] == "sandbox"


@override_settings(
    DEBUG=False,
    EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
    EMAIL_HOST="smtp.example.com",
    EMAIL_PORT=587,
    DEFAULT_FROM_EMAIL="no-reply@example.com",
    EMAIL_HOST_USER="user",
    EMAIL_HOST_PASSWORD="pass",
    OTP_SMS_PROVIDER="http",
    SMS_API_URL="https://sms.example.com/send",
    SMS_API_KEY="key",
    MADADKAR_PAYMENT_PROVIDER="zarinpal",
    MADADKAR_ZARINPAL_MERCHANT_ID="merchant",
)
def test_provider_readiness_summary_reports_production_ready_modes() -> None:
    """Provider readiness should become ready when required production settings exist."""
    summary = get_provider_readiness_summary()

    assert all(item["ready"] is True for item in summary.values())
    assert summary["payment"]["mode"] == "zarinpal"


def test_observability_initializers_are_noop_when_disabled_or_empty() -> None:
    """Observability initializers should be safe when external providers are not configured."""
    assert initialize_sentry(dsn="", environment="test") is False
    assert initialize_opentelemetry(service_name="jahadara", enabled=False) is False
