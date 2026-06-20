import os
import re
import smtplib
import logging
import mimetypes
import socket
import pathlib
import json
from email.message import EmailMessage
from email.utils import make_msgid


logger = logging.getLogger("mail_debug")


def _normalize_addresses(value):
    if not value:
        return []
    if isinstance(value, (list, tuple, set)):
        raw = ",".join([str(v) for v in value if v])
    else:
        raw = str(value)

    parts = re.split(r"[,;\n]+", raw)
    emails = []
    seen = set()
    for part in parts:
        item = part.strip()
        if not item or "@" not in item:
            continue
        lowered = item.lower()
        if lowered in seen:
            continue
        seen.add(lowered)
        emails.append(item)
    return emails


def send_b019_mail_smtp(recipient_email, subject, body_text, attachment_bytes=None, attachment_filename=None, cc_email=None, public_link=None, public_token=None):
    """
    Send B019 mail with acknowledgement link instead of PDF attachment.
    
    Args:
        recipient_email: Main recipient email (client)
        subject: Email subject
        body_text: Email body text
        attachment_bytes: DEPRECATED - no longer used
        attachment_filename: DEPRECATED - no longer used
        cc_email: CC recipients (team leader, members, technical expert, observer)
        public_link: Public link to B019 form
        public_token: Public token for acknowledgement
    """
    to_emails = _normalize_addresses(recipient_email)
    cc_emails = _normalize_addresses(cc_email)

    if not to_emails:
        return {"status": "error", "message": "No valid recipient email address found."}

    from_mail = os.getenv("EMAIL_HOST_USER", "certification.testing@bsc-icc.com")
    password = os.getenv("EMAIL_HOST_PASSWORD", "L.477511897490ag")
    smtp_host = os.getenv("EMAIL_HOST", "smtp.office365.com")
    smtp_port = int(os.getenv("EMAIL_PORT", 587))

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = from_mail
    msg["To"] = ", ".join(to_emails)
    if cc_emails:
        msg["Cc"] = ", ".join(cc_emails)

    message_id = make_msgid(domain=from_mail.split("@")[-1])
    msg["Message-ID"] = message_id

    plain_text = (body_text or "").strip()
    
    # Add public link information if provided
    if public_link:
        plain_text += f"\n\n{'='*60}\n"
        plain_text += f"VIEW & ACKNOWLEDGE B019 FORM:\n"
        plain_text += f"{public_link}\n"
        plain_text += f"{'='*60}\n"
        plain_text += f"\nPlease use the link above to view the B019 form and acknowledge receipt.\n"
        plain_text += f"All recipients (team leader, team members, technical expert, observer, and client) must acknowledge.\n"
    
    msg.set_content(plain_text)

    recipients = to_emails + cc_emails

    logger.warning(f"[B019_MAIL_SERVICE] Sending via SMTP: {smtp_host}:{smtp_port}")
    logger.warning(f"[B019_MAIL_SERVICE] From: {from_mail}")
    logger.warning(f"[B019_MAIL_SERVICE] To: {to_emails}")
    if cc_emails:
        logger.warning(f"[B019_MAIL_SERVICE] Cc: {cc_emails}")
    logger.warning(f"[B019_MAIL_SERVICE] Message-ID: {message_id}")
    if public_link:
        logger.warning(f"[B019_MAIL_SERVICE] Public Link: {public_link}")

    try:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=60) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(from_mail, password)
            refused = server.sendmail(from_mail, recipients, msg.as_string())

        if refused:
            return {
                "status": "error",
                "message": f"SMTP refused recipients: {', '.join(refused.keys())}",
                "message_id": message_id,
            }

        logger.warning("[B019_MAIL_SERVICE] SUCCESS: SMTP accepted mail")
        return {
            "status": "success",
            "message": "SMTP accepted the mail for delivery",
            "message_id": message_id,
            "to": to_emails,
            "cc": cc_emails,
            "from": from_mail,
            "smtp": smtp_host,
            "public_link": public_link,
            "public_token": public_token,
        }
    except Exception as exc:
        logger.error(f"[B019_MAIL_SERVICE] ERROR: {exc}")
        # On DNS/connection errors, persist the message locally for inspection/retry
        try:
            errstr = str(exc)
            if isinstance(exc, socket.gaierror) or 'getaddrinfo' in errstr.lower():
                out_dir = pathlib.Path('logs') / 'outbound_emails'
                out_dir.mkdir(parents=True, exist_ok=True)
                out_file = out_dir / f"{message_id.strip('<>')}.eml"
                with out_file.open('wb') as fh:
                    fh.write(msg.as_bytes())
                logger.warning(f"[B019_MAIL_SERVICE] Saved outbound message to {out_file}")
                return {"status": "saved", "message": f"Saved message locally due to network error: {errstr}", "message_id": message_id, "path": str(out_file)}
        except Exception:
            # fall through to return generic error
            pass

        return {"status": "error", "message": str(exc), "message_id": message_id}
