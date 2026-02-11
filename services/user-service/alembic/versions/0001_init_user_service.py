# ============================================
# File: hccvn-runtime/services/user-service/alembic/versions/0001_init_user_service.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): alembic, sqlalchemy, sqlalchemy.dialects
# Imports (VI): alembic, sqlalchemy, sqlalchemy.dialects
# Functions (EN): upgrade, downgrade
# Functions (VI): upgrade, downgrade
# Classes (EN): none
# Classes (VI): none
# Variables (EN): revision, down_revision, branch_labels, depends_on
# Variables (VI): revision, down_revision, branch_labels, depends_on
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
0001_init_user_service

EN: Initial migration for user-service - create core tables for user profiles,
    behavior tracking, and AI learning state.
    
    Revision: 0001_init_user_service
    
VI: Di chuyển ban đầu cho user-service - tạo bảng cốt lõi cho hồ sơ người dùng,
    theo dõi hành động và trạng thái học tập AI.

Revises:
Revision ID: 0001_init_user_service
Create Date: 2026-01-03 00:00:00.000000

Tables Created:
1. user_profiles - User profile with department, role, position, AI consent
2. user_behaviors - Append-only behavior log with metadata
3. ai_learning_states - AI learning context and feedback state
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# EN: revision identifiers, used by Alembic
# VI: các định danh revision, được sử dụng bởi Alembic
revision = '0001_init_user_service'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    EN: Create user-service tables
    VI: Tạo bảng user-service
    """
    
    # ========== CREATE user_profiles TABLE ==========
    op.create_table(
        'user_profiles',
        
        # EN: Primary key - User ID from auth-service (UUID)
        # VI: Khóa chính - ID người dùng từ auth-service (UUID)
        sa.Column('user_id', sa.Uuid(), nullable=False),
        
        # EN: Government department name
        # VI: Tên bộ phận chính phủ
        sa.Column('department', sa.String(255), nullable=True),
        
        # EN: User role for RBAC
        # VI: Vai trò người dùng cho RBAC
        sa.Column('role', sa.String(50), nullable=True, server_default='RECEIVER'),
        
        # EN: Job position/title
        # VI: Chức vị/chức danh công việc
        sa.Column('position', sa.String(255), nullable=True),
        
        # EN: Consent flag for AI learning
        # VI: Cờ sự đồng ý cho học tập AI
        sa.Column('consent_ai_learning', sa.Boolean(), nullable=False, server_default=sa.false()),
        
        # EN: Profile creation timestamp (immutable)
        # VI: Thời điểm tạo hồ sơ (bất biến)
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        
        # EN: Last update timestamp
        # VI: Thời điểm cập nhật lần cuối
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        
        sa.PrimaryKeyConstraint('user_id'),
    )
    
    # EN: Create indexes for query performance
    # VI: Tạo chỉ mục để tối ưu hóa hiệu suất truy vấn
    op.create_index('ix_user_profiles_user_id', 'user_profiles', ['user_id'], unique=True)
    op.create_index('ix_user_profiles_created_at', 'user_profiles', ['created_at'])
    op.create_index('ix_user_profiles_consent_ai_learning', 'user_profiles', ['consent_ai_learning'])
    
    # ========== CREATE user_behaviors TABLE ==========
    op.create_table(
        'user_behaviors',
        
        # EN: Primary key - Event ID (UUID)
        # VI: Khóa chính - ID sự kiện (UUID)
        sa.Column('id', sa.Uuid(), nullable=False),
        
        # EN: User ID from auth-service
        # VI: ID người dùng từ auth-service
        sa.Column('user_id', sa.Uuid(), nullable=False),
        
        # EN: Action type
        # VI: Loại hành động
        sa.Column('action_type', sa.String(100), nullable=False),
        
        # EN: Source of action
        # VI: Nguồn hành động
        sa.Column('source', sa.String(50), nullable=False, server_default='web'),
        
        # EN: Event metadata in JSONB format
        # VI: Siêu dữ liệu sự kiện dưới dạng JSONB
        sa.Column('metadata', postgresql.JSONB(), nullable=True),
        
        # EN: Event creation timestamp (immutable, append-only)
        # VI: Thời điểm tạo sự kiện (bất biến, chỉ ghi thêm)
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        
        sa.PrimaryKeyConstraint('id'),
    )
    
    # EN: Create indexes for query performance
    # VI: Tạo chỉ mục để tối ưu hóa hiệu suất truy vấn
    op.create_index('ix_user_behaviors_user_id', 'user_behaviors', ['user_id'])
    op.create_index('ix_user_behaviors_action_type', 'user_behaviors', ['action_type'])
    op.create_index('ix_user_behaviors_source', 'user_behaviors', ['source'])
    op.create_index('ix_user_behaviors_created_at', 'user_behaviors', ['created_at'])
    op.create_index('ix_user_behaviors_user_created', 'user_behaviors', ['user_id', 'created_at'])
    
    # ========== CREATE ai_learning_states TABLE ==========
    op.create_table(
        'ai_learning_states',
        
        # EN: Primary key - User ID (unique one-to-one)
        # VI: Khóa chính - ID người dùng (một-một duy nhất)
        sa.Column('user_id', sa.Uuid(), nullable=False),
        
        # EN: AI model confidence score (0.0-1.0)
        # VI: Điểm tự tin của mô hình AI (0.0-1.0)
        sa.Column('confidence_score', sa.Float(), nullable=False, server_default='0.5'),
        
        # EN: Timestamp of last user feedback
        # VI: Thời điểm phản hồi cuối cùng của người dùng
        sa.Column('last_feedback', sa.DateTime(), nullable=True),
        
        # EN: AI model version identifier
        # VI: Định danh phiên bản mô hình AI
        sa.Column('model_version', sa.String(50), nullable=False, server_default='1.0'),
        
        # EN: User-specific AI context in JSONB format
        # VI: Bối cảnh AI cụ thể người dùng dưới dạng JSONB
        sa.Column('ai_context', postgresql.JSONB(), nullable=False, server_default='{}'),
        
        # EN: State creation timestamp
        # VI: Thời điểm tạo trạng thái
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        
        # EN: Last update timestamp
        # VI: Thời điểm cập nhật lần cuối
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        
        sa.PrimaryKeyConstraint('user_id'),
    )
    
    # EN: Create indexes for query performance
    # VI: Tạo chỉ mục để tối ưu hóa hiệu suất truy vấn
    op.create_index('ix_ai_learning_states_user_id', 'ai_learning_states', ['user_id'], unique=True)
    op.create_index('ix_ai_learning_states_confidence_score', 'ai_learning_states', ['confidence_score'])
    op.create_index('ix_ai_learning_states_model_version', 'ai_learning_states', ['model_version'])
    op.create_index('ix_ai_learning_states_updated_at', 'ai_learning_states', ['updated_at'])


def downgrade() -> None:
    """
    EN: Drop all user-service tables
    VI: Xóa tất cả các bảng user-service
    """
    
    # EN: Drop tables in reverse order (respecting foreign keys if any)
    # VI: Xóa các bảng theo thứ tự ngược (tôn trọng khóa ngoại nếu có)
    op.drop_index('ix_ai_learning_states_updated_at')
    op.drop_index('ix_ai_learning_states_model_version')
    op.drop_index('ix_ai_learning_states_confidence_score')
    op.drop_index('ix_ai_learning_states_user_id')
    op.drop_table('ai_learning_states')
    
    op.drop_index('ix_user_behaviors_user_created')
    op.drop_index('ix_user_behaviors_created_at')
    op.drop_index('ix_user_behaviors_source')
    op.drop_index('ix_user_behaviors_action_type')
    op.drop_index('ix_user_behaviors_user_id')
    op.drop_table('user_behaviors')
    
    op.drop_index('ix_user_profiles_consent_ai_learning')
    op.drop_index('ix_user_profiles_created_at')
    op.drop_index('ix_user_profiles_user_id')
    op.drop_table('user_profiles')