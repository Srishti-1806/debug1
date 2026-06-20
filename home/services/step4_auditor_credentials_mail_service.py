"""
Step 4: Auditor Account Credentials Mail Service
Sends newly created auditor account credentials via SMTP with fallback to local storage on DNS/connection errors.
"""
import os
import re
import smtplib
import logging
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


def send_step4_credentials_mail_smtp(recipient_email, full_name, username, temp_password, cc_email=None):
    """
    Send Step 4 auditor account credentials via SMTP with fallback to local file storage on DNS errors.
    
    Args:
        recipient_email: Email address to send credentials to
        full_name: Auditor's full name
        username: Generated username
        temp_password: Temporary password
        cc_email: Optional CC email address
    
    Returns:
        dict with status, message, message_id, and optional path (if saved locally)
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
    msg["Subject"] = "Your BSCIC Auditor Account Credentials"
    msg["From"] = from_mail
    msg["To"] = ", ".join(to_emails)
    if cc_emails:
        msg["Cc"] = ", ".join(cc_emails)

    message_id = make_msgid(domain=from_mail.split("@")[-1])
    msg["Message-ID"] = message_id

    # Create HTML email with credentials
    html_content = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 8px 8px 0 0;">
            <h1 style="margin: 0; font-size: 28px;">Welcome to BSCIC Auditor Portal</h1>
        </div>
        
        <div style="background: #f9f9f9; padding: 30px; border-radius: 0 0 8px 8px; border: 1px solid #e0e0e0;">
            <p style="color: #333; font-size: 16px;">Dear {full_name},</p>
            
            <p style="color: #666; font-size: 14px; line-height: 1.6;">
                Your auditor account has been successfully created. Please use the credentials below to log in to the BSCIC Auditor Portal.
            </p>
            
            <div style="background: white; border-left: 4px solid #667eea; padding: 20px; margin: 20px 0; border-radius: 4px;">
                <p style="color: #999; font-size: 12px; margin: 0 0 10px 0; text-transform: uppercase;">Account Credentials</p>
                
                <div style="margin-bottom: 15px;">
                    <p style="color: #666; font-size: 12px; margin: 0; font-weight: bold;">Username</p>
                    <p style="color: #333; font-size: 16px; font-family: monospace; font-weight: 600; margin: 5px 0 0 0; word-break: break-all;">{username}</p>
                </div>
                
                <div style="margin-bottom: 15px;">
                    <p style="color: #666; font-size: 12px; margin: 0; font-weight: bold;">Temporary Password</p>
                    <p style="color: #333; font-size: 16px; font-family: monospace; font-weight: 600; margin: 5px 0 0 0; word-break: break-all;">{temp_password}</p>
                </div>
            </div>
            
            <div style="background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 20px 0; border-radius: 4px;">
                <p style="color: #856404; font-size: 13px; margin: 0;">
                    <strong>Important:</strong> Please change your password immediately after your first login. This temporary password should not be shared with anyone.
                </p>
            </div>
            
            <p style="color: #666; font-size: 14px; line-height: 1.6;">
                If you did not request this account or have any questions, please contact the BSCIC Certification Team.
            </p>
            
            <p style="color: #999; font-size: 12px; margin-top: 30px; padding-top: 20px; border-top: 1px solid #e0e0e0;">
                This is an automated message from BSCIC Auditor Portal. Please do not reply to this email.
            </p>
        </div>
    </div>
    """

    plain_text = f"""
Dear {full_name},

Your auditor account has been successfully created. Please use the credentials below to log in to the BSCIC Auditor Portal.

ACCOUNT CREDENTIALS
==================
Username: {username}
Password: {temp_password}

IMPORTANT: Please change your password immediately after your first login. This temporary password should not be shared with anyone.

If you have any questions, please contact the BSCIC Certification Team.

---
This is an automated message from BSCIC Auditor Portal.
    """.strip()

    msg.set_content(plain_text)
    msg.add_alternative(html_content, subtype='html')

    recipients = to_emails + cc_emails

    logger.warning(f"[STEP4_CREDENTIALS_MAIL] Sending via SMTP: {smtp_host}:{smtp_port}")
    logger.warning(f"[STEP4_CREDENTIALS_MAIL] From: {from_mail}")
    logger.warning(f"[STEP4_CREDENTIALS_MAIL] To: {to_emails}")
    if cc_emails:
        logger.warning(f"[STEP4_CREDENTIALS_MAIL] Cc: {cc_emails}")
    logger.warning(f"[STEP4_CREDENTIALS_MAIL] Message-ID: {message_id}")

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

        logger.warning("[STEP4_CREDENTIALS_MAIL] SUCCESS: SMTP accepted mail")
        return {
            "status": "success",
            "message": "SMTP accepted the credentials email for delivery",
            "message_id": message_id,
            "to": to_emails,
            "cc": cc_emails,
            "from": from_mail,
            "smtp": smtp_host,
        }
    except Exception as exc:
        logger.error(f"[STEP4_CREDENTIALS_MAIL] ERROR: {exc}")
        # On DNS/connection errors, persist the message locally for inspection/retry
        try:
            errstr = str(exc)
            if isinstance(exc, socket.gaierror) or 'getaddrinfo' in errstr.lower():
                out_dir = pathlib.Path('logs') / 'outbound_emails'
                out_dir.mkdir(parents=True, exist_ok=True)
                out_file = out_dir / f"{message_id.strip('<>')}.eml"
                with out_file.open('wb') as fh:
                    fh.write(msg.as_bytes())
                logger.warning(f"[STEP4_CREDENTIALS_MAIL] Saved outbound message to {out_file}")
                return {"status": "saved", "message": f"Saved message locally due to network error: {errstr}", "message_id": message_id, "path": str(out_file)}
        except Exception:
            pass

        return {"status": "error", "message": str(exc), "message_id": message_id}
