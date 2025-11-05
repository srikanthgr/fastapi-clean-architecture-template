"""
Advanced logging configuration using Loguru for the clean architecture.

This module provides a centralized logging system that can be used across
all layers of the clean architecture.
"""

import sys
from pathlib import Path
from typing import Any

from loguru import logger


class LoggerConfig:
    """Configuration class for Loguru logger."""

    def __init__(
        self,
        log_level: str = "INFO",
        log_file: str | None = None,
        rotation: str = "10 MB",
        retention: str = "7 days",
        format_string: str | None = None,
    ):
        self.log_level = log_level
        self.log_file = log_file or "logs/app.log"
        self.rotation = rotation
        self.retention = retention
        self.format_string = format_string or self._get_default_format()

    def _get_default_format(self) -> str:
        """Get default log format string."""
        return (
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        )

    def configure_logger(self) -> None:
        """Configure the logger with the specified settings."""
        # Remove default handler
        logger.remove()

        # Add console handler
        logger.add(
            sys.stdout,
            level=self.log_level,
            format=self.format_string,
            colorize=True,
            backtrace=True,
            diagnose=True,
        )

        # Add file handler if log_file is specified
        if self.log_file:
            log_path = Path(self.log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)

            logger.add(
                self.log_file,
                level=self.log_level,
                format=self.format_string,
                rotation=self.rotation,
                retention=self.retention,
                compression="zip",
                backtrace=True,
                diagnose=True,
            )

    def add_handler(
        self,
        sink: Any,
        level: str = "INFO",
        format_string: str | None = None,
        **kwargs: Any,
    ) -> int:
        """Add a custom handler to the logger."""
        return logger.add(
            sink,
            level=level,
            format=format_string or self.format_string,
            **kwargs,
        )

    def remove_handler(self, handler_id: int) -> None:
        """Remove a handler by its ID."""
        logger.remove(handler_id)


class CleanArchitectureLogger:
    """Logger wrapper for clean architecture components."""

    def __init__(self, name: str):
        self.name = name
        self._logger = logger.bind(component=name)

    def debug(self, message: str, **kwargs: Any) -> None:
        """Log debug message."""
        self._logger.debug(message, **kwargs)

    def info(self, message: str, **kwargs: Any) -> None:
        """Log info message."""
        self._logger.info(message, **kwargs)

    def warning(self, message: str, **kwargs: Any) -> None:
        """Log warning message."""
        self._logger.warning(message, **kwargs)

    def error(self, message: str, **kwargs: Any) -> None:
        """Log error message."""
        self._logger.error(message, **kwargs)

    def critical(self, message: str, **kwargs: Any) -> None:
        """Log critical message."""
        self._logger.critical(message, **kwargs)

    def exception(self, message: str, **kwargs: Any) -> None:
        """Log exception with traceback."""
        self._logger.exception(message, **kwargs)

    def bind(self, **kwargs: Any) -> "CleanArchitectureLogger":
        """Create a new logger instance with additional context."""
        return CleanArchitectureLogger(f"{self.name}.{kwargs.get('layer', 'unknown')}")


def get_logger(name: str) -> CleanArchitectureLogger:
    """Get a logger instance for the specified component."""
    return CleanArchitectureLogger(name)


def configure_logging(
    log_level: str = "INFO",
    log_file: str | None = None,
    **kwargs: Any,
) -> None:
    """Configure the global logger."""
    config = LoggerConfig(log_level=log_level, log_file=log_file, **kwargs)
    config.configure_logger()


# Layer-specific logger factories
def get_domain_logger(component: str) -> CleanArchitectureLogger:
    """Get a logger for domain layer components."""
    return get_logger(f"domain.{component}")


def get_application_logger(component: str) -> CleanArchitectureLogger:
    """Get a logger for application layer components."""
    return get_logger(f"application.{component}")


def get_infrastructure_logger(component: str) -> CleanArchitectureLogger:
    """Get a logger for infrastructure layer components."""
    return get_logger(f"infrastructure.{component}")


def get_presentation_logger(component: str) -> CleanArchitectureLogger:
    """Get a logger for presentation layer components."""
    return get_logger(f"presentation.{component}")


def get_cross_cutting_logger(component: str) -> CleanArchitectureLogger:
    """Get a logger for cross-cutting concerns."""
    return get_logger(f"cross_cutting.{component}")


# Context managers for structured logging
class LogContext:
    """Context manager for adding structured context to logs."""

    def __init__(self, logger: CleanArchitectureLogger, **context: Any):
        self.logger = logger
        self.context = context
        self.original_bind = None

    def __enter__(self) -> "LogContext":
        self.original_bind = self.logger._logger
        self.logger._logger = self.logger._logger.bind(**self.context)
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if self.original_bind:
            self.logger._logger = self.original_bind


# Performance logging decorator
def log_performance(logger: CleanArchitectureLogger):
    """Decorator to log function performance."""

    def decorator(func):
        def wrapper(*args, **kwargs):
            import time

            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                logger.info(
                    f"Function {func.__name__} completed successfully",
                    execution_time=execution_time,
                    function=func.__name__,
                )
                return result
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(
                    f"Function {func.__name__} failed",
                    execution_time=execution_time,
                    function=func.__name__,
                    error=str(e),
                )
                raise

        return wrapper

    return decorator


# Initialize default logging configuration
configure_logging()
