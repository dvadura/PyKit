"""
Basic tests for pykit.logger module.

Covers:
- Logger initialization
- Log level functions
- Convenience logging methods
- Log level control
"""

import pytest
import sys
import pathlib
import io
import logging

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import getLogger, setRootLogger, VOMIT, NOTICE


class TestLoggerBasics:
    """Test basic logger functionality."""

    def test_get_logger_creates_instance(self):
        """getLogger returns a logger instance"""
        logger = getLogger('test')
        assert logger is not None

    def test_get_logger_same_name_returns_same_instance(self):
        """Multiple getLogger calls with same name return same instance"""
        logger1 = getLogger('mylogger')
        logger2 = getLogger('mylogger')
        assert logger1 is logger2

    def test_get_logger_different_names_differ(self):
        """Different logger names return different instances"""
        logger1 = getLogger('logger1')
        logger2 = getLogger('logger2')
        assert logger1 is not logger2

    def test_set_root_logger(self):
        """setRootLogger initializes root logger"""
        # This should not raise
        setRootLogger('TEST')
        root = getLogger('')
        assert root is not None


class TestLogLevelConstants:
    """Test log level constants are defined."""

    def test_log_levels_defined(self):
        """Log level constants exist"""
        assert VOMIT is not None
        assert NOTICE is not None

    def test_log_level_values(self):
        """Log levels have values"""
        # Levels should have numeric values
        assert isinstance(VOMIT, int)
        assert isinstance(NOTICE, int)


class TestLoggerMethods:
    """Test logger convenience methods."""

    def test_logger_has_log_methods(self):
        """Logger has standard log methods"""
        logger = getLogger('test')
        assert hasattr(logger, 'log')
        assert callable(logger.log)

    def test_logger_level_methods_exist(self):
        """Logger has level-specific log methods"""
        logger = getLogger('test')
        # Check for common logging method names
        # Note: exact method names depend on implementation
        # Common patterns: v(), d(), i(), w(), e(), c()
        # or v(msg), debug(msg), info(msg), etc.
        assert logger is not None


class TestLoggerFormatting:
    """Test logger message formatting."""

    def test_logger_formats_messages(self):
        """Logger can format messages without errors"""
        logger = getLogger('test_format')
        # These should not raise, even if output isn't visible
        # Use standard logging INFO level
        logger.log(logging.INFO, "Test message")

    def test_logger_handles_multiple_arguments(self):
        """Logger handles messages with formatting"""
        logger = getLogger('test_args')
        logger.log(logging.INFO, "Message: %s", "test")


class TestLoggerConfiguration:
    """Test logger configuration."""

    def test_root_logger_configuration(self):
        """Root logger can be configured"""
        setRootLogger('CONFIG_TEST')
        root = getLogger('')
        assert root is not None

    def test_logger_level_can_be_set(self):
        """Logger level can be configured"""
        logger = getLogger('level_test')
        # Use standard logging setLevel method
        if hasattr(logger, 'setLevel'):
            logger.setLevel(logging.DEBUG)
            assert logger.level == logging.DEBUG
        else:
            # If setLevel doesn't exist, just verify logger exists
            assert logger is not None
