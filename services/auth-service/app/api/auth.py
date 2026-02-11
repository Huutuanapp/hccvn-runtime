# ============================================
# File: hccvn-runtime/services/auth-service/app/api/auth.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): fastapi, sqlalchemy.orm, logging, app.core.database, app.core.config, app.models.user, app.schemas, app.services, app.services.token_issuer, app.services.use_cases.register_user_use_case, app.services.repositories.sqlalchemy_user_repository
# Imports (VI): fastapi, sqlalchemy.orm, logging, app.core.database, app.core.config, app.models.user, app.schemas, app.services, app.services.token_issuer, app.services.use_cases.register_user_use_case, app.services.repositories.sqlalchemy_user_repository
# Functions (EN): get_current_user, register_user, login_user, refresh_access_token, get_user_profile, enable_2fa, verify_2fa, disable_2fa
# Functions (VI): get_current_user, register_user, login_user, refresh_access_token, get_user_profile, enable_2fa, verify_2fa, disable_2fa
# Classes (EN): none
# Classes (VI): none
# Variables (EN): settings, logger, router
# Variables (VI): settings, logger, router
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
# File: services/auth-service/app/api/auth.py
"""
Authentication API (SECURITY-FROZEN, BACKWARD COMPATIBLE)

EN:
- Auth-service issues JWT (RS256).
- Legacy JWT verification kept ONLY for internal admin/auth endpoints.
- Gateway remains the SINGLE trust boundary for runtime authorization.

VI:
- Auth-service chỉ PHÁT HÀNH JWT (RS256).
- Xác thực JWT legacy chỉ dùng NỘI BỘ (admin/auth).
- Gateway là ranh giới tin cậy DUY NHẤT cho runtime.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
import logging

from app.core.database import get_db
from app.core.config import get_settings
from app.models.user import User, UserRole
from app.schemas import (
    UserRegisterRequest,
    UserRegisterResponse,
    UserLoginRequest,
    UserLoginResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    UserProfileResponse,
    Enable2FARequest,
    Enable2FAResponse,
    Verify2FARequest,
    Verify2FAResponse,
    Disable2FARequest,
    Disable2FAResponse,
)

# 🔒 Legacy services (kept for backward compatibility)
from app.services import (
    hash_password,
    verify_password,
    validate_password_strength,
    verify_token,            # ⚠️ LEGACY – internal only
    create_refresh_token,
    TOTPService,
)

# ✅ NEW – RS256 issuer (official)
from app.services.token_issuer import issue_token, issue_refresh_token

# ✅ DDD LAYER IMPORTS
from app.services.use_cases.register_user_use_case import RegisterUserUseCase, UserAlreadyExistsError
from app.services.repositories.sqlalchemy_user_repository import SQLAlchemyUserRepository

settings = get_settings()
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


# ======================================================
# INTERNAL DEPENDENCY (GATEWAY VERIFIED)
# ======================================================

async def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    """
    EN:
    - Dependency to get current authenticated user from JWT token.
    - Trusts Gateway JWT verification (Gateway is single trust boundary).
    - Only called through Gateway with valid tokens.
    - Does NOT verify JWT signature (gateway already verified).

    VI:
    - Dependency lấy user hiện tại từ JWT token đã xác thực.
    - Tin tưởng Gateway đã verify JWT (Gateway là ranh giới tin cậy duy nhất).
    - CHỈ được gọi qua Gateway với token hợp lệ.
    - KHÔNG verify chữ ký JWT (gateway đã verify rồi).
    """

    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
        )

    # Safe extraction: auth_header is guaranteed non-None by check above
    token = auth_header.replace("Bearer ", "", 1).strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Empty token in Authorization header",
        )

    try:
        # EN: Decode without verification - gateway has already verified the JWT
        # VI: Decode không verify - gateway đã verify rồi
        from jose import jwt as jose_jwt
        payload = jose_jwt.decode(
            token,
            key="",  # Dummy key, verification disabled
            options={"verify_signature": False}
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token format",
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing user ID",
        )

    try:
        user_id = int(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID in token",
        )

    try:
        user = db.query(User).filter(User.id == user_id).first()
    except Exception as e:
        logger.error(f"Database query failed for user_id {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi hệ thống. Vui lòng thử lại.",
        )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Người dùng không tồn tại",
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị khóa",
        )

    return user


# ======================================================
# REGISTRATION
# ======================================================

@router.post("/register", response_model=UserRegisterResponse)
async def register_user(
    user_data: UserRegisterRequest,
    db: Session = Depends(get_db),
):
    """
    ✅ INTERFACE LAYER: Maps DTO → use case → DTO
    No business logic, no DB queries here.
    """
    try:
        # Instantiate repository (infrastructure injection)
        user_repo = SQLAlchemyUserRepository(db)
        
        # Instantiate use case (application layer)
        use_case = RegisterUserUseCase(user_repo)
        
        # Execute use case (framework-agnostic)
        result = await use_case.execute(user_data)
        
        logger.info("user_registered", extra={"user_id": result["user_id"]})
        
        return UserRegisterResponse(
            success=True,
            message="Đăng ký thành công",
            user=result,
        )
    
    except UserAlreadyExistsError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


# ======================================================
# LOGIN (RS256 – OFFICIAL)
# ======================================================

@router.post("/login", response_model=UserLoginResponse)
async def login_user(
    login_data: UserLoginRequest,
    db: Session = Depends(get_db),
):
    # Validate email input
    if not login_data.email:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Email không được để trống",
        )
    
    email = login_data.email.lower().strip()
    if not email:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Email không hợp lệ",
        )
    
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không đúng",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản không còn hoạt động",
        )

    # ADMIN + 2FA flow giữ nguyên
    if user.role == UserRole.ADMIN and user.totp_enabled:
        return UserLoginResponse(
            access_token="",
            refresh_token="",
            token_type="bearer",
            user={
                "email": user.email,
                "requires_2fa": True,
                "message": "Yêu cầu xác thực hai yếu tố",
            },
        )

    access_token = issue_token(
        user_id=str(user.id),
        role=user.role.value,
    )

    refresh_token = issue_refresh_token(user_id=str(user.id))

    logger.info("user_login_success", extra={"user_id": user.id})
    return UserLoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=user.to_dict(),
    )


# ======================================================
# REFRESH TOKEN (ACCESS TOKEN = RS256)
# ======================================================

@router.post("/refresh", response_model=RefreshTokenResponse)
async def refresh_access_token(
    token_data: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    """
    Refresh access token using RS256 refresh token.
    
    EN: Validates refresh token and issues new access token.
    VI: Xác thực refresh token và phát hành access token mới.
    """
    from app.core.security import verify_refresh_token
    
    payload = verify_refresh_token(token_data.refresh_token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token không hợp lệ hoặc đã hết hạn",
        )

    user_id = int(payload["sub"])
    user = db.query(User).filter(User.id == user_id).first()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản không hợp lệ",
        )

    access_token = issue_token(
        user_id=str(user.id),
        role=user.role.value,
    )

    logger.info("token_refreshed", extra={"user_id": user.id})
    return RefreshTokenResponse(
        access_token=access_token,
        token_type="bearer",
    )


# ======================================================
# PROFILE (INTERNAL)
# ======================================================

@router.get("/me", response_model=UserProfileResponse)
async def get_user_profile(
    current_user: User = Depends(get_current_user),
):
    return UserProfileResponse(
        id=current_user.id,
        email=current_user.email,
        role=current_user.role.value,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
    )


# ======================================================
# 2FA (ADMIN ONLY – INTERNAL)
# ======================================================

@router.post("/enable-2fa", response_model=Enable2FAResponse)
async def enable_2fa(
    request: Enable2FARequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Chỉ ADMIN mới được bật 2FA")

    totp = TOTPService()
    secret = totp.generate_secret()
    uri = totp.get_totp_uri(current_user.email, secret)
    qr = totp.generate_qr_code(uri)
    
    # EN: Generate backup recovery codes (8 codes, single-view promise)
    # VI: Tạo mã sao lưu khôi phục (8 mã, hứa hẹn chỉ xem một lần)
    plaintext_codes, hashed_codes = TOTPService.generate_backup_codes()

    current_user.totp_secret = secret
    current_user.totp_backup_codes = hashed_codes
    
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to enable 2FA for user {current_user.id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Không thể kích hoạt 2FA. Vui lòng thử lại.",
        )

    logger.info("2fa_enabled", extra={"user_id": current_user.id})
    return Enable2FAResponse(
        secret=secret, qr_code=qr, backup_codes=plaintext_codes
    )


@router.post("/verify-2fa", response_model=Verify2FAResponse)
async def verify_2fa(
    request: Verify2FARequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Verify 2FA TOTP code or backup code.
    
    EN: Validates TOTP code; if invalid, checks backup codes as fallback.
    VI: Xác thực mã TOTP; nếu không hợp lệ, kiểm tra mã sao lưu như dự phòng.
    
    Security:
    - TOTP codes: 6-digit, expire in 30 seconds
    - Backup codes: 8 characters, one-time use only
    """
    # Validate input
    if not request.code:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Mã xác thực không được để trống",
        )
    
    code = request.code.strip()
    if not code:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Mã xác thực không hợp lệ",
        )
    
    totp = TOTPService()
    
    # EN: Try TOTP first (preferred method)
    # VI: Thử TOTP trước tiên (phương pháp ưu tiên)
    if totp.verify_totp_code(current_user.totp_secret, code):
        current_user.totp_enabled = True
        try:
            db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to verify TOTP for user {current_user.id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Không thể xác thực 2FA. Vui lòng thử lại.",
            )
        logger.info("2fa_verified_totp", extra={"user_id": current_user.id})
        return Verify2FAResponse(success=True, message="2FA đã được kích hoạt")
    
    # EN: If TOTP invalid, try backup codes (fallback for lost authenticator)
    # VI: Nếu TOTP không hợp lệ, thử mã sao lưu (dự phòng cho mất ứng dụng xác thực)
    if current_user.totp_backup_codes:
        new_hashes = TOTPService.verify_backup_code(
            current_user.totp_backup_codes, code
        )
        
        if new_hashes is not None:
            # Backup code is valid - enable 2FA and update remaining codes
            current_user.totp_enabled = True
            current_user.totp_backup_codes = new_hashes
            
            try:
                db.commit()
            except Exception as e:
                db.rollback()
                logger.error(
                    f"Failed to verify backup code for user {current_user.id}: {e}"
                )
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Không thể xác thực mã sao lưu. Vui lòng thử lại.",
                )
            
            # EN: Calculate remaining backup codes
            # VI: Tính toán số mã sao lưu còn lại
            # Safe split: handle empty string and None
            remaining = (
                len(new_hashes.split(','))
                if new_hashes and new_hashes.strip()
                else 0
            )
            
            logger.info(
                "2fa_verified_backup",
                extra={
                    "user_id": current_user.id,
                    "backup_codes_remaining": remaining,
                },
            )
            
            return Verify2FAResponse(
                success=True,
                message=f"2FA đã được kích hoạt. Mã sao lưu còn lại: {remaining}/8",
            )
    
    # EN: Both TOTP and backup codes failed
    # VI: Cả TOTP lẫn mã sao lưu đều không hợp lệ
    logger.warning("2fa_verification_failed", extra={"user_id": current_user.id})
    raise HTTPException(status_code=400, detail="Mã xác thực không hợp lệ hoặc hết hạn. Vui lòng thử lại.")


@router.post("/disable-2fa", response_model=Disable2FAResponse)
async def disable_2fa(
    request: Disable2FARequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Chỉ ADMIN mới được tắt 2FA")

    current_user.totp_secret = None
    current_user.totp_enabled = False
    current_user.totp_backup_codes = None
    
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to disable 2FA for user {current_user.id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Không thể tắt 2FA. Vui lòng thử lại.",
        )

    return Disable2FAResponse(success=True, message="2FA đã được tắt")
