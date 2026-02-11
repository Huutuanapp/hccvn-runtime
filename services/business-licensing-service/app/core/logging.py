# ============================================
# File: hccvn-runtime/services/business-licensing-service/app/core/logging.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): json, logging, sys, uuid, typing
# Imports (VI): json, logging, sys, uuid, typing
# Functions (EN): get_logger, inject_logger_context, generate_request_id
# Functions (VI): get_logger, inject_logger_context, generate_request_id
# Classes (EN): JsonFormatter
# Classes (VI): JsonFormatter
# Variables (EN): none
# Variables (VI): none
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File Path: services/business-licensing-service/app/core/logging.py

Purpose (EN):
Structured JSON logging utility for production-grade observability.
Outputs JSON format to stdout for Docker/Kubernetes log aggregation.

Purpose (VI):
Tiện ích ghi nhật ký JSON có cấu trúc để theo dõi cấp production.
Xuất định dạng JSON đến stdout cho tập hợp nhật ký Docker/Kubernetes.
"""

import json
import logging
import sys
import uuid
from typing import Any, Optional


class JsonFormatter(logging.Formatter):
	"""
	EN: Custom JSON formatter for structured logging.
	VI: Trình định dạng JSON tùy chỉnh để ghi nhật ký có cấu trúc.
	"""

	def format(self, record: logging.LogRecord) -> str:
		"""
		EN: Format a log record as JSON.
		VI: Định dạng một bản ghi nhật ký dưới dạng JSON.
		"""
		log_data: dict[str, Any] = {
			"timestamp": self.formatTime(record, self.datefmt),
			"service": getattr(record, "service", "unknown"),
			"level": record.levelname,
			"message": record.getMessage(),
		}

		# EN: Add optional fields if present
		# VI: Thêm các trường tùy chọn nếu có
		if hasattr(record, "request_id") and record.request_id:
			log_data["request_id"] = record.request_id
		if hasattr(record, "method") and record.method:
			log_data["method"] = record.method
		if hasattr(record, "path") and record.path:
			log_data["path"] = record.path
		if hasattr(record, "status_code") and record.status_code:
			log_data["status_code"] = record.status_code
		if hasattr(record, "duration_ms") and record.duration_ms:
			log_data["duration_ms"] = record.duration_ms
		if hasattr(record, "client_ip") and record.client_ip:
			log_data["client_ip"] = record.client_ip

		# EN: Add exception info if present
		# VI: Thêm thông tin ngoại lệ nếu có
		if record.exc_info:
			log_data["exception"] = self.formatException(record.exc_info)

		return json.dumps(log_data, ensure_ascii=False)


def get_logger(service_name: str) -> logging.Logger:
	"""
	EN: Get a structured JSON logger for a service.
	   Outputs to stdout only.
	VI: Lấy một trình ghi nhật ký JSON có cấu trúc cho một dịch vụ.
	   Xuất chỉ đến stdout.
	"""
	logger = logging.getLogger(service_name)

	# EN: Prevent duplicate handlers if logger already configured
	# VI: Ngăn chặn trình xử lý trùng lặp nếu trình ghi nhật ký đã được định cấu hình
	if logger.handlers:
		return logger

	logger.setLevel(logging.INFO)

	# EN: Create stdout handler
	# VI: Tạo trình xử lý stdout
	handler = logging.StreamHandler(sys.stdout)
	handler.setLevel(logging.INFO)

	# EN: Use custom JSON formatter
	# VI: Sử dụng trình định dạng JSON tùy chỉnh
	formatter = JsonFormatter()
	handler.setFormatter(formatter)

	logger.addHandler(handler)

	# EN: Prevent propagation to root logger
	# VI: Ngăn chặn lan truyền đến trình ghi nhật ký gốc
	logger.propagate = False

	return logger


def inject_logger_context(
	logger: logging.Logger,
	**kwargs: Optional[Any],
) -> None:
	"""
	EN: Inject context into all log records from this logger.
	VI: Tiêm bối cảnh vào tất cả các bản ghi nhật ký từ trình ghi nhật ký này.
	"""
	for key, value in kwargs.items():
		setattr(logger, key, value)


def generate_request_id() -> str:
	"""
	EN: Generate a unique request ID (UUID4).
	VI: Tạo ID yêu cầu duy nhất (UUID4).
	"""
	return str(uuid.uuid4())