# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/adapters/email_ingest.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): email, imaplib, typing, email.message, settings
# Imports (VI): email, imaplib, typing, email.message, settings
# Functions (EN): fetch_unread
# Functions (VI): fetch_unread
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings
# Variables (VI): settings
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
import email
import imaplib
from typing import Callable
from email.message import Message

from app.core.settings import get_settings

settings = get_settings()


def fetch_unread(process_attachment: Callable[[bytes, str, str], None]):
    mail = imaplib.IMAP4_SSL(settings.IMAP_HOST, settings.IMAP_PORT)
    mail.login(settings.IMAP_USERNAME, settings.IMAP_PASSWORD)
    mail.select(settings.IMAP_MAILBOX)

    status, messages = mail.search(None, "UNSEEN")
    if status != "OK":
        return

    for num in messages[0].split():
        status, msg_data = mail.fetch(num, "(RFC822)")
        if status != "OK":
            continue
        msg = email.message_from_bytes(msg_data[0][1])
        for part in msg.walk():
            if part.get_content_maintype() == "multipart":
                continue
            if part.get("Content-Disposition") is None:
                continue
            filename = part.get_filename()
            if not filename:
                continue
            payload = part.get_payload(decode=True)
            if payload:
                process_attachment(payload, filename, msg.get("From", ""))
        # mark as seen
        mail.store(num, "+FLAGS", "(\\Seen)")

    mail.close()
    mail.logout()
