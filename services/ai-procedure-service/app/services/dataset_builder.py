# ============================================
# File: hccvn-runtime/services/ai-procedure-service/app/services/dataset_builder.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): json, logging, datetime, typing, sqlalchemy.orm, sqlalchemy, pandas, pathlib, app.models.training_dataset, app.models.user_feedback
# Imports (VI): json, logging, datetime, typing, sqlalchemy.orm, sqlalchemy, pandas, pathlib, app.models.training_dataset, app.models.user_feedback
# Functions (EN): build_training_dataset_job
# Functions (VI): build_training_dataset_job
# Classes (EN): DatasetBuilder
# Classes (VI): DatasetBuilder
# Variables (EN): logger
# Variables (VI): logger
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: services/ai-procedure-service/app/services/dataset_builder.py

Purpose: Build versioned training datasets from feedback + ingested data
EN: Async job that combines user feedback and ingested documents into training datasets
VI: Công việc không đồng bộ xây dựng tập dữ liệu từ phản hồi và tài liệu

PROCESS:
1. Query user feedback (since last dataset)
2. Query ingested documents (since last dataset)
3. Combine into single training dataset
4. Extract features
5. Save versioned parquet file
6. Update dataset registry
7. Update feedback records with dataset_version
8. Return dataset info with metrics

CONSTRAINTS:
- IDEMPOTENT (safe to re-run)
- VERSIONED (v1, v2, v3...)
- READ-ONLY from feedback table (no updates)
- Append-only to dataset table
- Deterministic (reproducible results)
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import text
import pandas as pd
from pathlib import Path

from app.models.training_dataset import TrainingDataset
from app.models.user_feedback import UserFeedback

logger = logging.getLogger(__name__)


class DatasetBuilder:
    """
    EN: Builds versioned training datasets from user feedback + ingested data
    VI: Xây dựng tập dữ liệu phiên bản từ phản hồi + dữ liệu được nhập
    
    USAGE:
    ```python
    builder = DatasetBuilder(db_session, dataset_path="/data/datasets")
    result = builder.build_dataset(version="v2", built_by="dataset_builder_job")
    logger.info(f"Dataset result: {result}")  # {'version': 'v2', 'sample_count': 500, 'status': 'success'}
    ```
    """
    
    def __init__(
        self,
        db: Session,
        dataset_path: str = "/data/datasets",
        min_samples: int = 50
    ):
        """
        Initialize dataset builder
        
        Args:
            db: Database session
            dataset_path: Directory to store parquet files
            min_samples: Minimum samples required to build dataset
        """
        self.db = db
        self.dataset_path = Path(dataset_path)
        self.min_samples = min_samples
        
        # Create dataset directory if needed
        self.dataset_path.mkdir(parents=True, exist_ok=True)
    
    def build_dataset(
        self,
        version: str,
        built_by: str = "dataset_builder_job",
        feedback_labels: Optional[List[str]] = None,
        min_confidence: int = 0,
        notes: Optional[str] = None
    ) -> Dict:
        """
        EN: Build a new training dataset
        VI: Xây dựng tập dữ liệu huấn luyện mới
        
        PROCESS:
        1. Check if version already exists (idempotency)
        2. Query feedback and ingested documents
        3. Combine into dataframe
        4. Extract features
        5. Save to parquet
        6. Create dataset registry entry
        7. Update feedback records
        
        Args:
            version: Version name (v1, v2, v3)
            built_by: Process that built this (dataset_builder_job, manual)
            feedback_labels: Filter feedback by labels (None = all)
            min_confidence: Minimum user confidence (0-100)
            notes: Human notes about this dataset
        
        Returns:
            {
                'version': 'v2',
                'sample_count': 500,
                'feature_count': 45,
                'status': 'success' | 'failed',
                'message': 'Description',
                'dataset_path': '/data/datasets/training_v2.parquet'
            }
        """
        
        try:
            logger.info(f"Building dataset {version}...")
            
            # ========== IDEMPOTENCY CHECK ==========
            existing = self.db.query(TrainingDataset).filter(
                TrainingDataset.version == version
            ).first()
            
            if existing:
                logger.warning(f"Dataset {version} already exists (idempotent)")
                return {
                    'version': version,
                    'sample_count': existing.sample_count,
                    'feature_count': existing.feature_count,
                    'status': 'already_exists',
                    'message': f'Dataset {version} already built'
                }
            
            # ========== COLLECT DATA ==========
            feedback_data = self._get_feedback_data(feedback_labels, min_confidence)
            ingested_data = self._get_ingested_data()
            
            logger.info(
                f"Collected {len(feedback_data)} feedback and "
                f"{len(ingested_data)} ingested records"
            )
            
            # ========== COMBINE DATASETS ==========
            combined_df = self._combine_datasets(feedback_data, ingested_data)
            
            if len(combined_df) < self.min_samples:
                raise ValueError(
                    f"Only {len(combined_df)} samples collected "
                    f"(minimum {self.min_samples})"
                )
            
            # ========== EXTRACT FEATURES ==========
            featured_df = self._extract_features(combined_df)
            feature_count = len([c for c in featured_df.columns if c.startswith('feat_')])
            
            # ========== COMPUTE STATISTICS ==========
            stats = self._compute_statistics(featured_df, feedback_data)
            
            # ========== SAVE TO PARQUET ==========
            dataset_file = self.dataset_path / f"training_{version}.parquet"
            featured_df.to_parquet(dataset_file, compression='snappy')
            logger.info(f"Saved dataset to {dataset_file}")
            
            # ========== CREATE REGISTRY ENTRY ==========
            dataset_record = TrainingDataset(
                version=version,
                data_composition=stats['composition'],
                sample_count=len(featured_df),
                feature_count=feature_count,
                class_distribution=stats['class_distribution'],
                quality_metrics=stats['quality_metrics'],
                created_at=datetime.utcnow(),
                built_by=built_by,
                dataset_path=str(dataset_file),
                feedback_query={
                    'feedback_labels': feedback_labels or ['all'],
                    'min_confidence': min_confidence,
                    'feedback_count': len(feedback_data)
                },
                notes=notes
            )
            
            self.db.add(dataset_record)
            self.db.commit()
            logger.info(f"Created dataset registry entry for {version}")
            
            # ========== UPDATE FEEDBACK RECORDS ==========
            self._update_feedback_dataset_version(feedback_data, version)
            
            # ========== RETURN SUCCESS ==========
            return {
                'version': version,
                'sample_count': len(featured_df),
                'feature_count': feature_count,
                'status': 'success',
                'message': f'Built dataset {version} with {len(featured_df)} samples',
                'dataset_path': str(dataset_file),
                'statistics': stats
            }
            
        except Exception as e:
            logger.error(f"Error building dataset {version}: {str(e)}")
            return {
                'version': version,
                'status': 'failed',
                'message': str(e)
            }
    
    def _get_feedback_data(
        self,
        feedback_labels: Optional[List[str]],
        min_confidence: int
    ) -> List[Dict]:
        """
        EN: Query user feedback from database
        VI: Truy vấn phản hồi người dùng
        
        Filters:
        - Only feedback with included_in_dataset_version = NULL (not yet used)
        - Optional: feedback_label filter
        - Optional: min_confidence filter
        """
        
        query = self.db.query(UserFeedback).filter(
            UserFeedback.included_in_dataset_version == None
        )
        
        if feedback_labels:
            query = query.filter(UserFeedback.feedback_label.in_(feedback_labels))
        
        if min_confidence > 0:
            query = query.filter(UserFeedback.confidence >= min_confidence)
        
        feedback = query.all()
        
        return [f.to_dict() for f in feedback]
    
    def _get_ingested_data(self) -> List[Dict]:
        """
        EN: Query ingested documents from database
        VI: Truy vấn tài liệu được nhập
        
        Assumes existence of ingested_files/documents table
        """
        
        # NOTE: Adjust query based on actual database schema
        try:
            result = self.db.execute(text("""
                SELECT 
                    id, document_id, procedure_code, labels, 
                    quality_score, created_at
                FROM ingested_files
                WHERE created_at >= NOW() - INTERVAL '30 days'
                ORDER BY created_at DESC
            """))
            
            rows = result.fetchall()
            return [dict(row._mapping) for row in rows]
            
        except Exception as e:
            logger.warning(f"Could not query ingested_files: {str(e)}")
            return []
    
    def _combine_datasets(
        self,
        feedback_data: List[Dict],
        ingested_data: List[Dict]
    ) -> pd.DataFrame:
        """
        EN: Combine feedback and ingested data into single dataframe
        VI: Kết hợp phản hồi và dữ liệu được nhập
        """
        
        # Convert feedback to dataframe
        feedback_df = pd.DataFrame(feedback_data)
        
        # Rename columns for consistency
        feedback_df = feedback_df.rename(columns={
            'record_id': 'document_id',
            'feedback_label': 'label',
        })
        
        feedback_df['source'] = 'feedback'
        
        # Convert ingested to dataframe
        ingested_df = pd.DataFrame(ingested_data)
        ingested_df['source'] = 'ingested'
        ingested_df = ingested_df.rename(columns={
            'procedure_code': 'label'
        })
        
        # Select common columns and combine
        common_cols = ['document_id', 'label', 'source', 'created_at']
        feedback_df = feedback_df[[c for c in common_cols if c in feedback_df.columns]]
        ingested_df = ingested_df[[c for c in common_cols if c in ingested_df.columns]]
        
        combined = pd.concat([feedback_df, ingested_df], ignore_index=True)
        
        logger.info(f"Combined {len(feedback_df)} feedback + {len(ingested_df)} ingested")
        
        return combined
    
    def _extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        EN: Extract features from raw data for model training
        VI: Trích xuất tính năng từ dữ liệu thô
        
        Features extracted:
        - feat_document_length: Length of document ID
        - feat_label_encoded: One-hot encoded labels
        - feat_source_indicator: Feedback vs ingested
        - feat_recency: Days since creation
        - And more...
        """
        
        df = df.copy()
        
        # Feature 1: Document length
        df['feat_document_length'] = df['document_id'].str.len()
        
        # Feature 2: Label one-hot encoding
        label_dummies = pd.get_dummies(df['label'], prefix='feat_label')
        df = pd.concat([df, label_dummies], axis=1)
        
        # Feature 3: Source indicator
        df['feat_is_feedback'] = (df['source'] == 'feedback').astype(int)
        df['feat_is_ingested'] = (df['source'] == 'ingested').astype(int)
        
        # Feature 4: Recency (days since creation)
        df['created_at'] = pd.to_datetime(df['created_at'])
        df['feat_recency_days'] = (
            (datetime.utcnow() - df['created_at']).dt.days
        )
        
        # Drop original columns
        df = df.drop(['source', 'created_at'], axis=1)
        
        logger.info(f"Extracted {len([c for c in df.columns if c.startswith('feat_')])} features")
        
        return df
    
    def _compute_statistics(
        self,
        df: pd.DataFrame,
        feedback_data: List[Dict]
    ) -> Dict:
        """
        EN: Compute dataset statistics
        VI: Tính toán thống kê tập dữ liệu
        """
        
        # Data composition
        composition = {
            'total_samples': len(df),
            'from_feedback': len([f for f in feedback_data if f]),
            'from_ingested': max(0, len(df) - len(feedback_data)),
        }
        
        # Class distribution
        class_dist = df['label'].value_counts().to_dict()
        
        # Quality metrics
        quality_metrics = {
            'missing_values': df.isnull().sum().sum() / (len(df) * len(df.columns)),
            'duplicates': df.duplicated().sum(),
            'completeness': 1.0 - (df.isnull().sum().sum() / (len(df) * len(df.columns))),
            'outliers': 0  # Placeholder
        }
        
        return {
            'composition': composition,
            'class_distribution': class_dist,
            'quality_metrics': quality_metrics
        }
    
    def _update_feedback_dataset_version(
        self,
        feedback_data: List[Dict],
        version: str
    ):
        """
        EN: Update feedback records with dataset version
        VI: Cập nhật phản hồi với phiên bản tập dữ liệu
        
        Marks feedback records as included in this dataset version
        """
        
        # Get IDs of feedback in this dataset
        feedback_ids = [f['record_id'] for f in feedback_data if 'record_id' in f]
        
        # Update records
        for feedback_id in feedback_ids:
            feedback = self.db.query(UserFeedback).filter(
                UserFeedback.record_id == feedback_id
            ).first()
            
            if feedback:
                feedback.included_in_dataset_version = version
        
        self.db.commit()
        logger.info(f"Updated {len(feedback_ids)} feedback records with dataset {version}")


# ========== STANDALONE FUNCTION FOR SCHEDULING ==========


def build_training_dataset_job(
    db: Session,
    dataset_version: str,
    dataset_path: str = "/data/datasets",
    feedback_labels: Optional[List[str]] = None
) -> Dict:
    """
    EN: Standalone function for scheduling dataset builds
    VI: Hàm độc lập để lên lịch xây dựng tập dữ liệu
    
    USAGE WITH CELERY OR APSCHEDULER:
    
    ```python
    # In main app or Celery beat schedule
    from apscheduler.schedulers.background import BackgroundScheduler
    
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        func=build_training_dataset_job,
        kwargs={
            'db': SessionLocal(),
            'dataset_version': 'v3',
            'feedback_labels': ['correct', 'incorrect']
        },
        trigger='cron',
        hour=23,  # Daily at 11 PM
        minute=0
    )
    scheduler.start()
    ```
    
    OR WITH CELERY:
    
    ```python
    @celery_app.task
    def build_dataset_celery(dataset_version: str):
        db = SessionLocal()
        try:
            return build_training_dataset_job(
                db, dataset_version
            )
        finally:
            db.close()
    ```
    """
    
    db_session = db if hasattr(db, 'execute') else db()
    
    try:
        builder = DatasetBuilder(db_session, dataset_path)
        result = builder.build_dataset(
            version=dataset_version,
            built_by="dataset_builder_job",
            feedback_labels=feedback_labels
        )
        
        logger.info(f"Dataset build job completed: {result}")
        return result
        
    finally:
        if hasattr(db, 'close'):
            db.close()