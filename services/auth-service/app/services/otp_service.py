# ============================================
# File: hccvn-runtime/services/auth-service/app/services/otp_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): pyotp, qrcode, io, base64, secrets, string, typing, passlib.hash
# Imports (VI): pyotp, qrcode, io, base64, secrets, string, typing, passlib.hash
# Functions (EN): none
# Functions (VI): none
# Classes (EN): TOTPService
# Classes (VI): TOTPService
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/auth-service/app/services/totp_service.py
Purpose: Time-based One-Time Password (TOTP) service for 2FA
EN: Provides TOTP generation, verification, QR code generation for ADMIN 2FA
VI: Cung cấp tạo TOTP, xác minh, tạo mã QR cho 2FA ADMIN

SECURITY:
- TOTP secrets are 16-character Base32 strings
- Codes expire every 30 seconds
- Window of ±1 step (90 seconds total validity)
- Backup codes are bcrypt hashed
- Each backup code can only be used once
"""

import pyotp
import qrcode
import io
import base64
import secrets
import string
from typing import Tuple, List, Optional
from passlib.hash import bcrypt


class TOTPService:
    """
    Service for TOTP 2FA (Two-Factor Authentication).
    
    EN: Manages TOTP secrets, code generation, verification, and backup codes
    VI: Quản lý mã bí mật TOTP, tạo mã, xác minh và mã sao lưu
    """
    
    # ========== CONSTANTS ==========
    ISSUER_NAME = "HCCVN-AI"
    """
    EN: Issuer name displayed in authenticator apps
    VI: Tên tổ chức hiển thị trong ứng dụng xác thực
    """
    
    TOTP_INTERVAL = 30
    """
    EN: TOTP code validity period in seconds
    VI: Thời gian hợp lệ mã TOTP tính bằng giây
    """
    
    TOTP_DIGITS = 6
    """
    EN: Number of digits in TOTP code
    VI: Số chữ số trong mã TOTP
    """
    
    BACKUP_CODE_LENGTH = 8
    """
    EN: Length of each backup recovery code
    VI: Độ dài của mỗi mã khôi phục sao lưu
    """
    
    BACKUP_CODE_COUNT = 8
    """
    EN: Number of backup codes to generate
    VI: Số lượng mã sao lưu để tạo
    """
    
    # ========== TOTP SECRET GENERATION ==========
    
    @staticmethod
    def generate_secret() -> str:
        """
        Generate a new TOTP secret key.
        
        EN: Creates a random 16-character Base32 secret for TOTP
        VI: Tạo mã bí mật Base32 16 ký tự ngẫu nhiên cho TOTP
        
        Returns:
            str: Base32-encoded secret (e.g., "JBSWY3DPEHPK3PXP")
        
        Usage:
            secret = TOTPService.generate_secret()
            # Store in user.totp_secret
        """
        return pyotp.random_base32()
    
    # ========== TOTP CODE GENERATION ==========
    
    @staticmethod
    def get_totp_uri(secret: str, email: str) -> str:
        """
        Generate TOTP provisioning URI for QR code.
        
        EN: Creates otpauth:// URI for authenticator app scanning
        VI: Tạo URI otpauth:// để quét ứng dụng xác thực
        
        Args:
            secret: User's TOTP secret (Base32)
            email: User's email address (displayed in app)
        
        Returns:
            str: TOTP URI (e.g., "otpauth://totp/HCCVN-AI:user@example.com?secret=...")
        
        Format:
            otpauth://totp/{ISSUER}:{EMAIL}?secret={SECRET}&issuer={ISSUER}
        """
        totp = pyotp.TOTP(secret)
        return totp.provisioning_uri(
            name=email,
            issuer_name=TOTPService.ISSUER_NAME
        )
    
    @staticmethod
    def generate_qr_code(totp_uri: str) -> str:
        """
        Generate QR code image for TOTP URI.
        
        EN: Creates Base64-encoded PNG image of QR code
        VI: Tạo hình ảnh PNG mã hóa Base64 của mã QR
        
        Args:
            totp_uri: TOTP provisioning URI
        
        Returns:
            str: Base64-encoded PNG image (data:image/png;base64,...)
        
        Usage:
            qr_code = TOTPService.generate_qr_code(totp_uri)
            # Display in frontend: <img src="{qr_code}" />
        """
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(totp_uri)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to Base64
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return f"data:image/png;base64,{img_base64}"
    
    # ========== TOTP CODE VERIFICATION ==========
    
    @staticmethod
    def verify_totp_code(secret: str, code: str, window: int = 1) -> bool:
        """
        Verify TOTP code against secret.
        
        EN: Validates 6-digit TOTP code with time window tolerance
        VI: Xác thực mã TOTP 6 chữ số với dung sai cửa sổ thời gian
        
        Args:
            secret: User's TOTP secret (Base32)
            code: 6-digit code from authenticator app
            window: Number of time steps to check (±1 = 90 seconds total)
        
        Returns:
            bool: True if code is valid, False otherwise
        
        Security:
            - Window of ±1 step = 90 seconds (30s * 3)
            - Prevents timing attacks
            - Codes expire every 30 seconds
        
        Usage:
            is_valid = TOTPService.verify_totp_code(user.totp_secret, "123456")
            if is_valid:
                # Grant access
        """
        if not secret or not code:
            return False
        
        try:
            totp = pyotp.TOTP(secret)
            return totp.verify(code, valid_window=window)
        except Exception:
            return False
    
    # ========== BACKUP CODES ==========
    
    @staticmethod
    def generate_backup_codes() -> Tuple[List[str], str]:
        """
        Generate backup recovery codes for 2FA.
        
        EN: Creates 8 random backup codes and returns plaintext + hashed versions
        VI: Tạo 8 mã sao lưu ngẫu nhiên và trả về phiên bản văn bản thuần + băm
        
        Returns:
            Tuple[List[str], str]:
                - List of plaintext backup codes (show to user ONCE)
                - Comma-separated bcrypt hashes (store in database)
        
        Format:
            Plaintext: ["AB12CD34", "EF56GH78", ...]
            Hashed: "$2b$12$...,hashed_code1,$2b$12$...,hashed_code2,..."
        
        Security:
            - Each code is 8 characters (uppercase + digits)
            - Codes are bcrypt hashed before storage
            - User must save plaintext codes (cannot be retrieved)
            - Each code can only be used once
        
        Usage:
            plaintext_codes, hashed_codes = TOTPService.generate_backup_codes()
            user.totp_backup_codes = hashed_codes
            # Display plaintext_codes to user ONCE
        """
        plaintext_codes = []
        hashed_codes = []
        
        for _ in range(TOTPService.BACKUP_CODE_COUNT):
            # Generate random code (uppercase + digits)
            code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) 
                          for _ in range(TOTPService.BACKUP_CODE_LENGTH))
            plaintext_codes.append(code)
            
            # Hash code with bcrypt
            hashed = bcrypt.hash(code)
            hashed_codes.append(hashed)
        
        # Store hashed codes as comma-separated string
        hashed_string = ','.join(hashed_codes)
        
        return plaintext_codes, hashed_string
    
    @staticmethod
    def verify_backup_code(hashed_codes_str: str, code: str) -> Optional[str]:
        """
        Verify backup code and return updated hash string.
        
        EN: Checks if backup code matches any stored hash, removes used code
        VI: Kiểm tra mã sao lưu khớp với bất kỳ băm nào được lưu trữ, loại bỏ mã đã sử dụng
        
        Args:
            hashed_codes_str: Comma-separated bcrypt hashes from database
            code: Plaintext backup code from user
        
        Returns:
            Optional[str]:
                - New comma-separated hash string (with used code removed) if valid
                - None if code is invalid or no codes left
        
        Security:
            - Each backup code can only be used once
            - Used codes are permanently removed
            - If no backup codes left, user must reconfigure 2FA
        
        Usage:
            new_hashes = TOTPService.verify_backup_code(user.totp_backup_codes, "AB12CD34")
            if new_hashes is not None:
                user.totp_backup_codes = new_hashes  # Update database
                # Grant access
            else:
                # Invalid code or no codes left
        """
        # Input validation
        if not hashed_codes_str or not code:
            return None
        
        # Strip and validate code format
        code = code.strip()
        if not code:
            return None
        
        # Safe split with validation
        hashed_list = [h.strip() for h in hashed_codes_str.split(',') if h.strip()]
        
        # Check each hash
        for i, hashed in enumerate(hashed_list):
            if bcrypt.verify(code, hashed):
                # Code is valid - remove it from list
                hashed_list.pop(i)
                
                # Return updated hash string (empty string if no codes left)
                return ','.join(hashed_list) if hashed_list else ""
        
        # No matching code found
        return None
    
    # ========== HELPER METHODS ==========
    
    @staticmethod
    def get_current_totp_code(secret: str) -> str:
        """
        Get current TOTP code for testing/debugging.
        
        EN: Generates current 6-digit code from secret (for testing only)
        VI: Tạo mã 6 chữ số hiện tại từ mã bí mật (chỉ để kiểm tra)
        
        Args:
            secret: User's TOTP secret (Base32)
        
        Returns:
            str: Current 6-digit TOTP code
        
        WARNING: Use only for testing. Production apps should use authenticator apps.
        """
        totp = pyotp.TOTP(secret)
        return totp.now()
    
    @staticmethod
    def format_backup_codes_for_display(codes: List[str]) -> str:
        """
        Format backup codes for user-friendly display.
        
        EN: Formats codes as numbered list for easy reading
        VI: Định dạng mã dưới dạng danh sách được đánh số để dễ đọc
        
        Args:
            codes: List of plaintext backup codes
        
        Returns:
            str: Formatted string with numbered codes
        
        Example:
            "1. AB12CD34\n2. EF56GH78\n3. IJ90KL12\n..."
        """
        return '\n'.join(f"{i+1}. {code}" for i, code in enumerate(codes))