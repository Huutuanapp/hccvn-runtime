# ============================================
# File: hccvn-runtime/services/auth-service/app/services/email_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): smtplib, email.mime.text, email.mime.multipart, typing, logging, app.core.config
# Imports (VI): smtplib, email.mime.text, email.mime.multipart, typing, logging, app.core.config
# Functions (EN): send_email, send_activation_email, send_password_reset_email, send_welcome_email
# Functions (VI): send_email, send_activation_email, send_password_reset_email, send_welcome_email
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, logger
# Variables (VI): settings, logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/auth-service/app/services/email_service.py
Purpose: Email delivery for account activation
EN: SMTP email service for sending activation links
VI: Dịch vụ email SMTP để gửi liên kết kích hoạt

SMTP CONFIGURATION:
- Supports Gmail, Outlook, custom SMTP servers
- TLS encryption required for production
- HTML email templates with Vietnamese content
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import logging
from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


def send_email(
    to_email: str,
    subject: str,
    html_content: str,
    plain_content: Optional[str] = None
) -> bool:
    """
    Send email via SMTP.
    
    EN: Generic email sending function with HTML support
    VI: Hàm gửi email chung với hỗ trợ HTML
    
    Args:
        to_email: Recipient email address
        subject: Email subject line
        html_content: HTML body content
        plain_content: Plain text fallback (optional)
        
    Returns:
        True if sent successfully, False otherwise
        
    Configuration (from .env):
        SMTP_HOST=smtp.gmail.com
        SMTP_PORT=587
        SMTP_USER=your-email@gmail.com
        SMTP_PASSWORD=your-app-password
        SMTP_FROM_EMAIL=your-email@gmail.com
        SMTP_FROM_NAME=HCCVN-AI System
        SMTP_TLS=True
        
    Example:
        success = send_email(
            to_email="user@example.com",
            subject="Welcome to HCCVN-AI",
            html_content="<h1>Welcome!</h1>"
        )
    
    Error Handling:
    - Logs errors but doesn't raise exceptions
    - Returns False on failure
    """
    try:
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL}>"
        message["To"] = to_email
        
        # Add plain text part (fallback)
        if plain_content:
            part1 = MIMEText(plain_content, "plain", "utf-8")
            message.attach(part1)
        
        # Add HTML part
        part2 = MIMEText(html_content, "html", "utf-8")
        message.attach(part2)
        
        # Connect to SMTP server
        if settings.SMTP_TLS:
            # Use TLS (recommended)
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
            server.starttls()
        else:
            # Plain connection (not recommended for production)
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
        
        # Login
        if settings.SMTP_USER and settings.SMTP_PASSWORD:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        
        # Send email
        server.sendmail(
            settings.SMTP_FROM_EMAIL,
            to_email,
            message.as_string()
        )
        
        # Close connection
        server.quit()
        
        logger.info(f"Email sent successfully to {to_email}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")
        return False


def send_activation_email(to_email: str, activation_token: str) -> bool:
    """
    Send account activation email.
    
    EN: Sends email with activation link for new user registration
    VI: Gửi email với liên kết kích hoạt cho đăng ký người dùng mới
    
    Args:
        to_email: User's email address
        activation_token: Unique activation token
        
    Returns:
        True if sent successfully, False otherwise
        
    Email Content:
    - Vietnamese subject and body
    - HTML formatted with button
    - Activation link expires in 24 hours
    - Instructions for user
        
    Example:
        success = send_activation_email(
            to_email="officer@hccvn.gov.vn",
            activation_token="abc123xyz"
        )
    """
    # Generate activation URL
    activation_url = f"{settings.FRONTEND_URL}/activate?token={activation_token}"
    
    # Greeting
    greeting = "Xin chào,"
    
    # HTML content
    html_content = f"""
    <!DOCTYPE html>
    <html lang="vi">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Kích hoạt tài khoản HCCVN-AI</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f4f4f4;
            }}
            .container {{
                background-color: white;
                padding: 30px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            h1 {{
                color: #2563eb;
                font-size: 24px;
                margin-bottom: 20px;
                border-bottom: 3px solid #2563eb;
                padding-bottom: 10px;
            }}
            .button {{
                display: inline-block;
                padding: 12px 30px;
                background-color: #2563eb;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                margin: 20px 0;
                font-weight: bold;
            }}
            .button:hover {{
                background-color: #1d4ed8;
            }}
            .info-box {{
                background-color: #fef3c7;
                border-left: 4px solid #f59e0b;
                padding: 15px;
                margin: 20px 0;
            }}
            .footer {{
                margin-top: 30px;
                padding-top: 20px;
                border-top: 1px solid #ddd;
                font-size: 12px;
                color: #666;
            }}
            .link {{
                color: #2563eb;
                word-break: break-all;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎉 Kích hoạt tài khoản HCCVN-AI</h1>
            
            <p>{greeting}</p>
            
            <p>Cảm ơn bạn đã đăng ký tài khoản trên Hệ thống AI Hỗ trợ Thủ tục Hành chính HCCVN.</p>
            
            <p>Để hoàn tất đăng ký và bắt đầu sử dụng hệ thống, vui lòng kích hoạt tài khoản của bạn bằng cách nhấp vào nút bên dưới:</p>
            
            <center>
                <a href="{activation_url}" class="button">
                    ✅ Kích hoạt tài khoản
                </a>
            </center>
            
            <div class="info-box">
                <strong>⚠️ Lưu ý quan trọng:</strong>
                <ul>
                    <li>Liên kết này chỉ có hiệu lực trong <strong>24 giờ</strong></li>
                    <li>Sau khi kích hoạt, bạn có thể đăng nhập bằng email và mật khẩu đã đăng ký</li>
                    <li>Nếu bạn không yêu cầu đăng ký tài khoản này, vui lòng bỏ qua email này</li>
                </ul>
            </div>
            
            <p>Nếu nút không hoạt động, bạn có thể sao chép và dán liên kết sau vào trình duyệt:</p>
            <p class="link">{activation_url}</p>
            
            <div class="footer">
                <p><strong>Hệ thống AI Hỗ trợ Thủ tục Hành chính</strong></p>
                <p>Email này được gửi tự động, vui lòng không trả lời.</p>
                <p>Nếu bạn cần hỗ trợ, vui lòng liên hệ quản trị viên hệ thống.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Plain text fallback
    plain_content = f"""
    Kích hoạt tài khoản HCCVN-AI
    
    {greeting}
    
    Cảm ơn bạn đã đăng ký tài khoản trên Hệ thống AI Hỗ trợ Thủ tục Hành chính HCCVN.
    
    Để hoàn tất đăng ký, vui lòng truy cập liên kết sau để kích hoạt tài khoản:
    {activation_url}
    
    Lưu ý:
    - Liên kết này chỉ có hiệu lực trong 24 giờ
    - Sau khi kích hoạt, bạn có thể đăng nhập bằng email và mật khẩu đã đăng ký
    - Nếu bạn không yêu cầu đăng ký tài khoản này, vui lòng bỏ qua email này
    
    ---
    Hệ thống AI Hỗ trợ Thủ tục Hành chính
    Email này được gửi tự động, vui lòng không trả lời.
    """
    
    # Send email
    return send_email(
        to_email=to_email,
        subject="🔐 Kích hoạt tài khoản HCCVN-AI",
        html_content=html_content,
        plain_content=plain_content
    )


def send_password_reset_email(to_email: str, reset_token: str) -> bool:
    """
    Send password reset email.
    
    EN: Sends email with password reset link
    VI: Gửi email với liên kết đặt lại mật khẩu
    
    Args:
        to_email: User's email address
        reset_token: Unique password reset token
        
    Returns:
        True if sent successfully, False otherwise
    """
    # Generate reset URL
    reset_url = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
    
    # Greeting
    greeting = "Xin chào,"
    
    # HTML content
    html_content = f"""
    <!DOCTYPE html>
    <html lang="vi">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Đặt lại mật khẩu HCCVN-AI</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f4f4f4;
            }}
            .container {{
                background-color: white;
                padding: 30px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            h1 {{
                color: #dc2626;
                font-size: 24px;
                margin-bottom: 20px;
                border-bottom: 3px solid #dc2626;
                padding-bottom: 10px;
            }}
            .button {{
                display: inline-block;
                padding: 12px 30px;
                background-color: #dc2626;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                margin: 20px 0;
                font-weight: bold;
            }}
            .button:hover {{
                background-color: #b91c1c;
            }}
            .info-box {{
                background-color: #fef3c7;
                border-left: 4px solid #f59e0b;
                padding: 15px;
                margin: 20px 0;
            }}
            .footer {{
                margin-top: 30px;
                padding-top: 20px;
                border-top: 1px solid #ddd;
                font-size: 12px;
                color: #666;
            }}
            .link {{
                color: #dc2626;
                word-break: break-all;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔒 Đặt lại mật khẩu HCCVN-AI</h1>
            
            <p>{greeting}</p>
            
            <p>Chúng tôi nhận được yêu cầu đặt lại mật khẩu cho tài khoản của bạn trên Hệ thống AI Hỗ trợ Thủ tục Hành chính HCCVN.</p>
            
            <p>Để đặt lại mật khẩu, vui lòng nhấp vào nút bên dưới:</p>
            
            <center>
                <a href="{reset_url}" class="button">
                    🔄 Đặt lại mật khẩu
                </a>
            </center>
            
            <div class="info-box">
                <strong>⚠️ Lưu ý quan trọng:</strong>
                <ul>
                    <li>Liên kết này chỉ có hiệu lực trong <strong>1 giờ</strong></li>
                    <li>Nếu bạn không yêu cầu đặt lại mật khẩu, vui lòng bỏ qua email này</li>
                    <li>Để bảo mật, không chia sẻ liên kết này với bất kỳ ai</li>
                </ul>
            </div>
            
            <p>Nếu nút không hoạt động, bạn có thể sao chép và dán liên kết sau vào trình duyệt:</p>
            <p class="link">{reset_url}</p>
            
            <div class="footer">
                <p><strong>Hệ thống AI Hỗ trợ Thủ tục Hành chính</strong></p>
                <p>Email này được gửi tự động, vui lòng không trả lời.</p>
                <p>Nếu bạn cần hỗ trợ, vui lòng liên hệ quản trị viên hệ thống.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Plain text fallback
    plain_content = f"""
    Đặt lại mật khẩu HCCVN-AI
    
    {greeting}
    
    Chúng tôi nhận được yêu cầu đặt lại mật khẩu cho tài khoản của bạn.
    
    Để đặt lại mật khẩu, vui lòng truy cập liên kết sau:
    {reset_url}
    
    Lưu ý:
    - Liên kết này chỉ có hiệu lực trong 1 giờ
    - Nếu bạn không yêu cầu đặt lại mật khẩu, vui lòng bỏ qua email này
    
    ---
    Hệ thống AI Hỗ trợ Thủ tục Hành chính
    Email này được gửi tự động, vui lòng không trả lời.
    """
    
    # Send email
    return send_email(
        to_email=to_email,
        subject="🔒 Đặt lại mật khẩu HCCVN-AI",
        html_content=html_content,
        plain_content=plain_content
    )


def send_welcome_email(to_email: str) -> bool:
    """
    Send welcome email after successful activation (optional).
    
    EN: Sends welcome message with getting started guide
    VI: Gửi tin nhắn chào mừng với hướng dẫn bắt đầu
    
    Args:
        to_email: User's email address
        
    Returns:
        True if sent successfully, False otherwise
    """
    # TODO: Implement welcome email
    pass