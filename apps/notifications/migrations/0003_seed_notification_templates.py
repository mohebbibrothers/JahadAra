"""Seed default cross-app notification templates."""

from django.db import migrations


def seed_templates(apps, schema_editor):
    """Seed editable default notification templates."""
    NotificationTemplate = apps.get_model("notifications", "NotificationTemplate")
    rows = [
        ("support.reply", "in_app", "پاسخ جدید پشتیبانی", "تیکت {ticket_number}", "برای تیکت {ticket_number} پاسخ جدید ثبت شد: {message}"),
        ("support.resolved", "in_app", "حل تیکت", "تیکت {ticket_number} حل شد", "تیکت «{subject}» حل شد. در صورت نیاز می‌توانید آن را بازگشایی کنید."),
        ("madadkar.payment_success", "in_app", "پرداخت موفق", "پرداخت شما ثبت شد", "پرداخت شما برای «{campaign_title}» با کد {ref_id} ثبت شد."),
        ("support.reply", "email", "پاسخ جدید پشتیبانی", "پاسخ جدید برای تیکت {ticket_number}", "برای تیکت {ticket_number} پاسخ جدید ثبت شد:\n{message}"),
        ("madadkar.payment_success", "email", "پرداخت موفق", "پرداخت موفق برای {campaign_title}", "پرداخت شما با کد {ref_id} ثبت شد."),
    ]
    for code, channel, title, subject, body in rows:
        NotificationTemplate.objects.get_or_create(
            code=code,
            channel=channel,
            defaults={"title": title, "subject_template": subject, "body_template": body},
        )


def noop_reverse(apps, schema_editor):
    """Keep templates on reverse to preserve admin edits."""


class Migration(migrations.Migration):
    """Seed editable notification templates."""

    dependencies = [("notifications", "0002_alter_notificationtemplate_code")]

    operations = [migrations.RunPython(seed_templates, noop_reverse)]
