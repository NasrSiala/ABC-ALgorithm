"""
Structured Logging Configuration
"""

import logging
import json
import sys
from typing import Any, Dict
from datetime import datetime
from pythonjsonlogger import jsonlogger

from .config import settings


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter with additional context"""
    
    def add_fields(self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]):
        """Add custom fields to log record"""
        super(CustomJsonFormatter, self).add_fields(log_record, record, message_dict)
        
        # Add timestamp
        if not log_record.get('timestamp'):
            log_record['timestamp'] = datetime.utcnow().isoformat()
        
        # Add log level
        if log_record.get('level'):
            log_record['level'] = log_record['level'].upper()
        else:
            log_record['level'] = record.levelname
        
        # Add environment
        log_record['environment'] = settings.ENVIRONMENT
        
        # Add application name
        log_record['app'] = settings.APP_NAME


def setup_logging():
    """Setup structured logging configuration"""
    
    # Create formatters
    if settings.ENVIRONMENT == "production":
        # JSON logging for production
        formatter = CustomJsonFormatter(
            '%(timestamp)s %(level)s %(name)s %(message)s'
        )
    else:
        # Human-readable logging for development
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.LOG_LEVEL))
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # File handler for errors
    if settings.ENVIRONMENT == "production":
        error_handler = logging.FileHandler('logs/error.log')
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        root_logger.addHandler(error_handler)
    
    # Set specific log levels for third-party libraries
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("celery").setLevel(logging.INFO)
    
    return root_logger


def get_logger(name: str) -> logging.Logger:
    """Get a configured logger instance"""
    return logging.getLogger(name)


class LoggerMixin:
    """Mixin to add logging capabilities to classes"""
    
    @property
    def logger(self) -> logging.Logger:
        """Get logger for the class"""
        return logging.getLogger(self.__class__.__name__)


# Context manager for adding context to logs
class LogContext:
    """Context manager for adding contextual information to logs"""
    
    def __init__(self, **kwargs):
        self.context = kwargs
        self._original_factory = None
    
    def __enter__(self):
        # Store original factory
        self._original_factory = logging.getLogRecordFactory()
        
        # Create new factory that adds context
        def record_factory(*args, **kwargs):
            record = self._original_factory(*args, **kwargs)
            for key, value in self.context.items():
                setattr(record, key, value)
            return record
        
        logging.setLogRecordFactory(record_factory)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        # Restore original factory
        logging.setLogRecordFactory(self._original_factory)


# Example usage:
"""
from .logging_config import setup_logging, get_logger, LogContext

# Setup logging once at app startup
setup_logging()

# Get logger in your module
logger = get_logger(__name__)

# Use logger
logger.info("Starting experiment", extra={"job_id": "123", "user_id": "456"})

# Use context manager for adding context
with LogContext(request_id="abc-123", user_id="user-456"):
    logger.info("Processing request")  # Will include request_id and user_id
"""
