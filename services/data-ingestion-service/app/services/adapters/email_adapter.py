# ============================================
# File: hccvn-runtime/services/data-ingestion-service/app/services/adapters/email_adapter.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): asyncio, email, email.mime.base, pathlib, typing, datetime, logging, imaplib, app.services.adapters.base_adapter, app.core.config
# Imports (VI): asyncio, email, email.mime.base, pathlib, typing, datetime, logging, imaplib, app.services.adapters.base_adapter, app.core.config
# Functions (EN): none
# Functions (VI): none
# Classes (EN): EmailAdapter
# Classes (VI): EmailAdapter
# Variables (EN): logger, SUPPORTED_EXTENSIONS
# Variables (VI): logger, SUPPORTED_EXTENSIONS
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: app/services/adapters/email_adapter.py
Purpose: Email IMAP adapter for fetching email attachments
EN: Connects to IMAP server and yields email attachments for ingestion
VI: Kết nối với máy chủ IMAP và lấy tệp đính kèm
"""

import asyncio
import email
from email.mime.base import MIMEBase
from pathlib import Path
from typing import AsyncIterator, Optional
from datetime import datetime
import logging
import imaplib

from app.services.adapters.base_adapter import BaseAdapter, IngestionSource
from app.core.config import settings


logger = logging.getLogger(__name__)

# Supported attachment extensions
SUPPORTED_EXTENSIONS = set(settings.EMAIL_ATTACHMENT_EXTENSIONS.split(","))


class EmailAdapter(BaseAdapter):
    """
    EN: Email IMAP adapter for fetching attachments
    
    Features:
    - IMAP connection and SSL/TLS support
    - Attachment filtering by extension
    - Email header tracking (From, Subject, Date)
    - Async operations
    
    VI: Bộ điều hợp IMAP để lấy tệp đính kèm
    """

    def __init__(
        self,
        user_id: str,
        imap_host: str = settings.EMAIL_IMAP_HOST,
        imap_port: int = settings.EMAIL_IMAP_PORT,
        username: str = settings.EMAIL_IMAP_USER,
        password: str = settings.EMAIL_IMAP_PASSWORD,
        mailbox: str = "INBOX"
    ):
        super().__init__(user_id)
        self.source_type = "email"
        self.imap_host = imap_host
        self.imap_port = imap_port
        self.username = username
        self.password = password
        self.mailbox = mailbox
        self.imap_client: Optional[imaplib.IMAP4_SSL] = None

    async def _connect(self) -> bool:
        """
        EN: Connect to IMAP server
        VI: Kết nối với máy chủ IMAP
        """
        try:
            loop = asyncio.get_event_loop()
            
            def connect_sync():
                return imaplib.IMAP4_SSL(self.imap_host, self.imap_port)
            
            self.imap_client = await loop.run_in_executor(None, connect_sync)
            self.imap_client.login(self.username, self.password)
            self.imap_client.select(self.mailbox)
            logger.info(f"Connected to IMAP: {self.imap_host}")
            return True
        except Exception as e:
            error_msg = f"IMAP connection failed: {str(e)}"
            logger.error(error_msg)
            self.errors.append(error_msg)
            return False

    async def fetch_sources(self) -> AsyncIterator[IngestionSource]:
        """
        EN: Fetch emails and yield attachments as IngestionSource objects
        VI: Lấy email và mang lại các tệp đính kèm
        """
        if not await self._connect():
            return

        try:
            loop = asyncio.get_event_loop()

            # Search for all emails
            def search_sync():
                _, email_ids = self.imap_client.search(None, "ALL")
                return email_ids[0].split()

            email_ids = await loop.run_in_executor(None, search_sync)
            logger.info(f"Found {len(email_ids)} emails in {self.mailbox}")

            for email_id in email_ids[:1000]:  # Process up to 1000 emails per run
                try:
                    # Fetch email
                    def fetch_sync():
                        _, msg_data = self.imap_client.fetch(email_id, "(RFC822)")
                        return msg_data[0][1]

                    msg_bytes = await loop.run_in_executor(None, fetch_sync)
                    msg = email.message_from_bytes(msg_bytes)

                    # Extract email metadata
                    email_from = msg.get("From", "unknown")
                    email_subject = msg.get("Subject", "no-subject")
                    email_date = msg.get("Date", "")

                    # Process attachments
                    for part in msg.walk():
                        if part.get_content_maintype() == "multipart":
                            continue

                        filename = part.get_filename()
                        if not filename:
                            continue

                        # Check file extension
                        ext = Path(filename).suffix.lstrip(".").lower()
                        if ext not in SUPPORTED_EXTENSIONS:
                            logger.debug(f"Skipping unsupported attachment: {filename}")
                            continue

                        try:
                            # Get attachment data
                            payload = part.get_payload(decode=True)
                            file_size = len(payload)

                            if file_size == 0:
                                logger.warning(f"Skipping empty attachment: {filename}")
                                continue

                            # Calculate checksum
                            checksum = await self.calculate_checksum(payload)

                            # Create IngestionSource
                            source = IngestionSource(
                                source_type="email",
                                source_path=f"email://{email_id.decode()}",
                                filename=filename,
                                content_type=part.get_content_type(),
                                file_size=file_size,
                                metadata={
                                    "email_from": email_from,
                                    "email_subject": email_subject,
                                    "email_date": email_date,
                                    "attachment_index": len([p for p in msg.walk() if p.get_filename()]),
                                }
                            )

                            self.total_files += 1
                            self.total_bytes += file_size
                            logger.info(f"Yielding email attachment: {filename} ({file_size} bytes)")

                            yield source

                        except Exception as e:
                            error_msg = f"Error processing attachment {filename}: {str(e)}"
                            logger.error(error_msg)
                            self.errors.append(error_msg)
                            continue

                except Exception as e:
                    error_msg = f"Error processing email {email_id}: {str(e)}"
                    logger.error(error_msg)
                    self.errors.append(error_msg)
                    continue

        finally:
            # Close connection
            if self.imap_client:
                try:
                    loop = asyncio.get_event_loop()
                    await loop.run_in_executor(None, self.imap_client.close)
                except Exception:
                    pass

