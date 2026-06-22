"""Domain-level notification helpers for cross-app event wiring."""

from __future__ import annotations

from typing import Any

from django.conf import settings
from django.db import transaction

from apps.notifications.choices import NotificationChannel, NotificationPriority
from apps.notifications.services import create_notification_event, dispatch_event
from apps.notifications.tasks import dispatch_notification_event_task


def emit_domain_notification(
    *,
    event_type: str,
    recipient: Any,
    payload: dict[str, Any],
    actor: Any | None = None,
    aggregate_type: str = "",
    aggregate_id: str = "",
    channels: list[str] | None = None,
    priority: str = NotificationPriority.NORMAL,
):
    """Create a domain notification event and schedule dispatch after commit."""
    selected_channels = channels or _default_channels(priority=priority)
    event = create_notification_event(
        event_type=event_type,
        recipients=[recipient],
        channels=selected_channels,
        payload=payload,
        actor=actor,
        aggregate_type=aggregate_type,
        aggregate_id=aggregate_id,
        priority=priority,
    )

    def _dispatch() -> None:
        if getattr(settings, "NOTIFICATIONS_ASYNC_DISPATCH", True):
            dispatch_notification_event_task.delay(event.pk)
        else:
            dispatch_event(event=event)

    transaction.on_commit(_dispatch)
    return event


def _default_channels(*, priority: str) -> list[str]:
    """Return default channels for domain notifications."""
    channels = [NotificationChannel.IN_APP]
    if getattr(settings, "NOTIFICATIONS_EMAIL_ENABLED", False):
        channels.append(NotificationChannel.EMAIL)
    if priority == NotificationPriority.URGENT and getattr(settings, "NOTIFICATIONS_SMS_ENABLED", False):
        channels.append(NotificationChannel.SMS)
    return channels


def notify_support_reply(*, ticket, message) -> None:
    """Notify a user about an admin reply to a support ticket."""
    emit_domain_notification(
        event_type="support.reply",
        recipient=ticket.owner,
        actor=message.author,
        aggregate_type="support_ticket",
        aggregate_id=ticket.ticket_number,
        payload={
            "title": "پاسخ جدید پشتیبانی",
            "message": message.body,
            "ticket_number": ticket.ticket_number,
            "subject": ticket.subject,
        },
    )


def notify_support_resolved(*, ticket, actor) -> None:
    """Notify a user that their support ticket was resolved."""
    emit_domain_notification(
        event_type="support.resolved",
        recipient=ticket.owner,
        actor=actor,
        aggregate_type="support_ticket",
        aggregate_id=ticket.ticket_number,
        payload={"title": "تیکت شما حل شد", "ticket_number": ticket.ticket_number, "subject": ticket.subject},
    )


def notify_madadkar_payment_success(*, payment) -> None:
    """Notify user after a successful Madadkar payment verification."""
    user = payment.participation.user
    emit_domain_notification(
        event_type="madadkar.payment_success",
        recipient=user,
        actor=user,
        aggregate_type="madadkar_payment",
        aggregate_id=str(payment.pk),
        payload={
            "title": "پرداخت شما با موفقیت ثبت شد",
            "campaign_title": payment.participation.campaign.title,
            "amount": payment.amount,
            "ref_id": payment.ref_id,
        },
        priority=NotificationPriority.HIGH,
    )
