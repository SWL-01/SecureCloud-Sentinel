"""
Layer 4: Structured logging (JSON format for CloudWatch)
"""

import logging
import sys
import json
from datetime import datetime
from typing import Any
from fastapi import Request


class JsonFormatter(logging.Formatter):
    """JSON log formatter for structured logging."""

    def format(self, record: logging.LogRecord) -> str:
        log_obj = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key, value in record.__dict__.items():
            if key not in ("name", "msg", "args", "created", "filename", "funcName",
                          "levelname", "levelno", "lineno", "module", "msecs",
                          "pathname", "process", "processName", "relativeCreated",
                          "stack_info", "exc_info", "exc_text", "thread", "threadName",
                          "message", "taskName"):
                log_obj[key] = value
        return json.dumps(log_obj)


def get_logger(name: str) -> logging.Logger:
    """Get a logger with JSON formatting."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


def log_request(logger: logging.Logger, request: Request, endpoint: str) -> None:
    """Log request metadata."""
    logger.info(
        "request",
        extra={
            "endpoint": endpoint,
            "method": request.method,
            "client": request.client.host if request.client else "unknown",
        },
    )
