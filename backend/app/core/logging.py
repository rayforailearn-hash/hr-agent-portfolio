"""
日志配置
"""
import logging
import logging.config
import sys
from pathlib import Path

from app.core.config import settings


class SafeStreamHandler(logging.StreamHandler):
    """Write logs even when the console uses a limited character encoding."""

    def handleError(self, record):
        error = sys.exc_info()[1]
        if not isinstance(error, UnicodeEncodeError):
            super().handleError(record)
            return

        try:
            message = self.format(record)
            escaped = message.encode(error.encoding, errors="backslashreplace")
            self.stream.write(escaped.decode(error.encoding) + self.terminator)
            self.flush()
        except (OSError, UnicodeError):
            super().handleError(record)


def setup_logging() -> None:
    """
    设置应用程序日志配置
    """
    # 如果日志目录不存在则创建
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": settings.LOG_FORMAT,
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
            "detailed": {
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(module)s - %(funcName)s - %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },
        "handlers": {
            "console": {
                "()": SafeStreamHandler,
                "level": settings.LOG_LEVEL,
                "formatter": "default",
                "stream": sys.stdout,
            },
            "file": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": settings.LOG_LEVEL,
                "formatter": "detailed",
                "filename": "logs/hr_agent.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
                "encoding": "utf-8",
            },
            "error_file": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": "ERROR",
                "formatter": "detailed",
                "filename": "logs/hr_agent_error.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
                "encoding": "utf-8",
            },
        },
        "loggers": {
            "": {  # 根日志记录器
                "level": settings.LOG_LEVEL,
                "handlers": ["console", "file", "error_file"],
                "propagate": False,
            },
            "uvicorn": {
                "level": "INFO",
                "handlers": ["console"],
                "propagate": False,
            },
            "sqlalchemy": {
                "level": "WARNING",
                "handlers": ["file"],
                "propagate": False,
            },
        },
    }

    logging.config.dictConfig(logging_config)
    logger = logging.getLogger(__name__)
    logger.info("日志配置设置完成")


# 创建全局日志记录器实例
logger = logging.getLogger(__name__)
