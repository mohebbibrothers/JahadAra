"""Factory registry for JahadAra tests."""

from .audit_logs import AuditLogFactory
from .auth import AdminUserFactory, UserFactory

try:
    from .madadkar import CampaignFactory, ParticipationFactory, PaymentFactory, SponsorFactory
except ImportError:  # pragma: no cover
    CampaignFactory = ParticipationFactory = PaymentFactory = SponsorFactory = None

__all__ = [
    "AdminUserFactory",
    "AuditLogFactory",
    "CampaignFactory",
    "ParticipationFactory",
    "PaymentFactory",
    "SponsorFactory",
    "UserFactory",
]
