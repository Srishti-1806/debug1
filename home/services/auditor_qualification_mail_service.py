import logging
import mimetypes
import os
import re
import smtplib
import socket
import pathlib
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


def _iter_attachment_paths(attachments):
    if not attachments:
        return []
    if isinstance(attachments, (str, os.PathLike)):
        return [str(attachments)]

    paths = []
    for item in attachments:
        if not item:
            continue
        if isinstance(item, (str, os.PathLike)):
            paths.append(str(item))
        elif isinstance(item, dict) and item.get("path"):
            paths.append(str(item["path"]))
    return paths


def _iter_attachment_payloads(attachments):
    if not attachments:
        return []

    if isinstance(attachments, (str, os.PathLike, dict, bytes, bytearray)):
        attachments = [attachments]

    payloads = []
    for item in attachments:
        if not item:
            continue

        if isinstance(item, (str, os.PathLike)):
            payloads.append({"kind": "path", "path": str(item)})
            continue

        if isinstance(item, dict):
            if item.get("path"):
                payloads.append({"kind": "path", "path": str(item["path"])})
                continue

            data = item.get("data") or item.get("content") or item.get("bytes")
            if data is not None:
                if isinstance(data, str):
                    data = data.encode("utf-8")
                payloads.append({
                    "kind": "bytes",
                    "data": data,
                    "filename": item.get("filename") or item.get("name") or "attachment.bin",
                    "mimetype": item.get("mimetype") or item.get("content_type"),
                })
            continue

        if isinstance(item, (bytes, bytearray)):
            payloads.append({"kind": "bytes", "data": bytes(item), "filename": "attachment.bin", "mimetype": None})

    return payloads


def send_auditor_qualification_mail_smtp(
    recipient_email,
    subject,
    html_content,
    attachments=None,
    cc_email=None,
    text_fallback=None,
):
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

    fallback = (text_fallback or "").strip() or "This email contains HTML content."
    msg.set_content(fallback)
    msg.add_alternative(html_content or "", subtype="html")

    attachment_payloads = _iter_attachment_payloads(attachments)
    for item in attachment_payloads:
        try:
            if item["kind"] == "path":
                path = item["path"]
                with open(path, "rb") as handle:
                    data = handle.read()
                filename = os.path.basename(path)
                mime, _ = mimetypes.guess_type(filename)
            else:
                data = item["data"]
                filename = item.get("filename") or "attachment.bin"
                mime = item.get("mimetype")
                if not mime:
                    mime, _ = mimetypes.guess_type(filename)

            if mime and "/" in mime:
                maintype, subtype = mime.split("/", 1)
            else:
                maintype, subtype = "application", "octet-stream"

            msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=filename)
        except FileNotFoundError:
            logger.warning(f"[AQ_MAIL_SERVICE_NEW] Attachment missing: {item.get('path')}")
        except Exception as exc:
            logger.warning(f"[AQ_MAIL_SERVICE_NEW] Failed to attach attachment: {exc}")

    recipients = to_emails + cc_emails

    logger.warning(f"[AQ_MAIL_SERVICE_NEW] Sending via SMTP: {smtp_host}:{smtp_port}")
    logger.warning(f"[AQ_MAIL_SERVICE_NEW] From: {from_mail}")
    logger.warning(f"[AQ_MAIL_SERVICE_NEW] To: {to_emails}")
    if cc_emails:
        logger.warning(f"[AQ_MAIL_SERVICE_NEW] Cc: {cc_emails}")
    if attachment_payloads:
        logger.warning(f"[AQ_MAIL_SERVICE_NEW] Attachments: {len(attachment_payloads)}")
    logger.warning(f"[AQ_MAIL_SERVICE_NEW] Message-ID: {message_id}")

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

        logger.warning("[AQ_MAIL_SERVICE_NEW] SUCCESS: SMTP accepted mail")
        return {
            "status": "success",
            "message": "SMTP accepted the mail for delivery",
            "message_id": message_id,
            "to": to_emails,
            "cc": cc_emails,
            "from": from_mail,
            "smtp": smtp_host,
        }
    except Exception as exc:
        logger.error(f"[AQ_MAIL_SERVICE_NEW] ERROR: {exc}")
        # Save outbound message locally on DNS/connection errors
        try:
            errstr = str(exc)
            if isinstance(exc, socket.gaierror) or 'getaddrinfo' in errstr.lower():
                out_dir = pathlib.Path('logs') / 'outbound_emails'
                out_dir.mkdir(parents=True, exist_ok=True)
                out_file = out_dir / f"{message_id.strip('<>')}.eml"
                with out_file.open('wb') as fh:
                    fh.write(msg.as_bytes())
                logger.warning(f"[AQ_MAIL_SERVICE_NEW] Saved outbound message to {out_file}")
                return {"status": "saved", "message": f"Saved message locally due to network error: {errstr}", "message_id": message_id, "path": str(out_file)}
        except Exception:
            pass
        return {"status": "error", "message": str(exc), "message_id": message_id}
