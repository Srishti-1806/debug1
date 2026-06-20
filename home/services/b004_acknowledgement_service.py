import json
import re
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.utils.html import escape

from home.models.b004_models import B004Acknowledgement
from home.utils import mailSend


B004_ACKNOWLEDGEMENT_NOTIFICATION_EMAILS = ["adviser1@bsc-icc.com", "abhisek.dogra@bsc-icc.com"]


def _resolve_b004_notification_sender(b004_form, sender_user=None):
    for user in (sender_user, getattr(b004_form, "created_by", None)):
        if user and getattr(user, "id", None):
            return user

    UserModel = get_user_model()
    fallback = UserModel.objects.filter(is_active=True, is_superuser=True).order_by("id").first()
    if fallback:
        return fallback

    return UserModel.objects.filter(is_active=True).exclude(email="").order_by("id").first()


def get_b004_auto_acknowledge_hours():
    try:
        return max(1, int(getattr(settings, "B004_AUTO_ACKNOWLEDGE_HOURS", 24)))
    except (TypeError, ValueError):
        return 24


def normalize_email_list(value):
    if not value:
        return []
    if isinstance(value, str):
        candidates = re.split(r"[,;\s]+", value)
    else:
        candidates = value

    emails = []
    seen = set()
    for item in candidates:
        email = str(item or "").strip().lower()
        if not email or "@" not in email or email in seen:
            continue
        seen.add(email)
        emails.append(email)
    return emails


def b004_auto_ack_due_at(base_time=None):
    return (base_time or timezone.now()) + timedelta(hours=get_b004_auto_acknowledge_hours())


def format_b004_acknowledged_at(value):
    if not value:
        return "-"
    if timezone.is_aware(value):
        value = timezone.localtime(value)
    return value.strftime("%d-%m-%Y %H:%M")


def create_or_update_b004_acknowledgement(b004_form, recipient_email, recipient_name="", cc_email=None):
    emails = normalize_email_list(recipient_email)
    if not emails:
        return None

    recipient_email = emails[0]
    now = timezone.now()
    acknowledgement, _ = B004Acknowledgement.objects.get_or_create(
        b004_form=b004_form,
        recipient_email=recipient_email,
        recipient_type="client",
        defaults={
            "recipient_name": recipient_name or "",
            "cc_emails": normalize_email_list(cc_email),
            "mail_sent_at": now,
            "auto_ack_due_at": b004_auto_ack_due_at(now),
        },
    )

    update_fields = ["mail_sent_at", "cc_emails", "updated_at"]
    acknowledgement.mail_sent_at = now
    acknowledgement.cc_emails = normalize_email_list(cc_email)
    if recipient_name and not acknowledgement.recipient_name:
        acknowledgement.recipient_name = recipient_name
        update_fields.append("recipient_name")
    if not acknowledgement.acknowledged:
        acknowledgement.auto_ack_due_at = b004_auto_ack_due_at(now)
        update_fields.append("auto_ack_due_at")
    acknowledgement.save(update_fields=update_fields)
    return acknowledgement


def acknowledge_b004_record(acknowledgement, recipient_name="", designation="", comments="", ip_address=None, auto=False):
    update_fields = ["updated_at"]
    if recipient_name:
        acknowledgement.recipient_name = recipient_name
        update_fields.append("recipient_name")
    if designation:
        acknowledgement.designation = designation
        update_fields.append("designation")
    if comments:
        acknowledgement.comments = comments
        update_fields.append("comments")

    if not acknowledgement.acknowledged:
        acknowledgement.acknowledged = True
        acknowledgement.acknowledged_at = timezone.now()
        acknowledgement.auto_acknowledged = bool(auto)
        acknowledgement.acknowledged_by_ip = ip_address
        update_fields.extend(["acknowledged", "acknowledged_at", "auto_acknowledged", "acknowledged_by_ip"])

    acknowledgement.save(update_fields=list(dict.fromkeys(update_fields)))
    return acknowledgement


def send_b004_acknowledgement_notification(acknowledgement, sender_user=None):
    b004_form = acknowledgement.b004_form
    sender = _resolve_b004_notification_sender(b004_form, sender_user=sender_user)

    to_emails = []
    creator_email = getattr(getattr(b004_form, "created_by", None), "email", None)
    if creator_email:
        to_emails.extend(normalize_email_list(creator_email))
    to_emails.extend(normalize_email_list(B004_ACKNOWLEDGEMENT_NOTIFICATION_EMAILS))
    to_emails = normalize_email_list(to_emails)

    cc_emails = normalize_email_list(acknowledgement.cc_emails)
    if not to_emails and cc_emails:
        to_emails = [cc_emails[0]]
        cc_emails = cc_emails[1:]
    if not to_emails:
        return {"status": "skipped", "message": "No auditor or CC email available for acknowledgement notification."}
    if not sender or not getattr(sender, "id", None):
        result = {"status": "skipped", "message": "No sender user available for acknowledgement notification."}
        acknowledgement.notification_result = result
        acknowledgement.save(update_fields=["notification_result", "updated_at"])
        return result

    actor = acknowledgement.recipient_name or acknowledgement.recipient_email
    mode = "automatically acknowledged" if acknowledgement.auto_acknowledged else "acknowledged"
    subject = f"B004 Audit Plan {mode.title()} - {b004_form.company_name or b004_form.arn or b004_form.pk}"
    acknowledged_at = format_b004_acknowledged_at(acknowledgement.acknowledged_at)
    comments = acknowledgement.comments or "-"
    designation = acknowledgement.designation or "-"

    body_html = f"""
        <div style="font-family:Arial,sans-serif;color:#1d2939;line-height:1.6;">
            <p>Hello,</p>
            <p>The B004 Audit Plan has been {escape(mode)}.</p>
            <table style="border-collapse:collapse;margin:12px 0;">
                <tr><td style="padding:6px 10px;border:1px solid #d0d5dd;"><b>Organization</b></td><td style="padding:6px 10px;border:1px solid #d0d5dd;">{escape(b004_form.company_name or "-")}</td></tr>
                <tr><td style="padding:6px 10px;border:1px solid #d0d5dd;"><b>Acknowledged By</b></td><td style="padding:6px 10px;border:1px solid #d0d5dd;">{escape(actor)}</td></tr>
                <tr><td style="padding:6px 10px;border:1px solid #d0d5dd;"><b>Designation</b></td><td style="padding:6px 10px;border:1px solid #d0d5dd;">{escape(designation)}</td></tr>
                <tr><td style="padding:6px 10px;border:1px solid #d0d5dd;"><b>Date</b></td><td style="padding:6px 10px;border:1px solid #d0d5dd;">{escape(acknowledged_at)}</td></tr>
                <tr><td style="padding:6px 10px;border:1px solid #d0d5dd;"><b>Comments</b></td><td style="padding:6px 10px;border:1px solid #d0d5dd;">{escape(comments)}</td></tr>
            </table>
            <p>Regards,<br><b>BSCIC</b></p>
        </div>
    """.strip()

    raw_result = mailSend(sender.id, ", ".join(to_emails), subject, body_html, cc=", ".join(cc_emails))
    try:
        result = json.loads(raw_result) if isinstance(raw_result, str) else raw_result
    except json.JSONDecodeError:
        result = {"status": "error", "message": str(raw_result or "")}

    acknowledgement.notification_result = result or {}
    if isinstance(result, dict) and result.get("status") == "success":
        acknowledgement.notification_sent_at = timezone.now()
        acknowledgement.save(update_fields=["notification_result", "notification_sent_at", "updated_at"])
    else:
        acknowledgement.save(update_fields=["notification_result", "updated_at"])
    return result


def auto_acknowledge_due_b004(sender_user=None):
    due_acknowledgements = B004Acknowledgement.objects.select_related("b004_form", "b004_form__created_by").filter(
        acknowledged=False,
        auto_ack_due_at__isnull=False,
        auto_ack_due_at__lte=timezone.now(),
        b004_form__active=True,
    )

    processed = []
    hours = get_b004_auto_acknowledge_hours()
    for acknowledgement in due_acknowledgements:
        acknowledge_b004_record(
            acknowledgement,
            comments=f"Automatically acknowledged because no client response was received within {hours} hours of sending the B004 audit plan.",
            auto=True,
        )
        result = send_b004_acknowledgement_notification(acknowledgement, sender_user=sender_user)
        processed.append({"acknowledgement": acknowledgement, "notification": result})
    return processed
