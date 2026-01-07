"""
Logging package that extends the default Logger to provide:

    1. A common log format that includes the logger name as well as the method
       that the log message was emitted from.
    2. The funcName() method to provide the name of the method being called from.
    3. The VOMIT log type to use for super verbose logs, VOMIT is one level of
       verbosity higher than DEBUG.

Typical use, import the pykit package:

import pykit

class SomeClass:
    def __init__(self):
        self.LOG = logger.getLogger(type(self).__name__)
    ...

    def method(self):
        self.LOG.i(f"entered method {blog.funcName()} called by {blog.funcName(CALLER)}")

if __name__ == '__main__':
    logger.setRootLogger("APP")
"""

from __future__ import annotations

import threading
from inspect import getframeinfo
from typing_extensions import Self

import logging
import sys
import pathlib

__all__ = ['VOMIT', 'NOTICE', 'HERE', 'CALLER', 'DEFAULT_LOG_LEVEL', 'funcName', 'getLogger', 'setRootLogger', 'getRootLogger',
           'mapDefaultLogLevel',
           'DLog', 'isDebug', 'getLoggerDict']

__author__ = 'Dennis Vadura <dennis.vadura@gmail.com>'
__status__ = 'production'
__version__ = '1.0.0'

VOMIT = logging.NOTSET + 1
logging.VOMIT = VOMIT
logging.addLevelName(VOMIT, 'VOMIT')

NOTICE = logging.WARNING - 1
logging.NOTICE = NOTICE
logging.addLevelName(NOTICE, 'NOTICE')

DEFAULT_LOG_LEVEL = NOTICE

HERE = 0
CALLER = 1


class _ThreadSafeList(list):
    """Thread-safe list wrapper using a lock for all operations."""

    def __init__(self):
        super().__init__()
        self._lock = threading.Lock()

    def append(self, item):
        with self._lock:
            return super().append(item)

    def pop(self, *args):
        with self._lock:
            return super().pop(*args)

    def insert(self, index, item):
        with self._lock:
            return super().insert(index, item)

    def __len__(self):
        with self._lock:
            return super().__len__()

    def __bool__(self):
        with self._lock:
            return super().__bool__()


LEVEL_STACK = _ThreadSafeList()

#
# Uses color codes from:
# https://gist.github.com/fnky/458719343aabd01cfb17a3a4f7296797
# also copied to ~/Documents/ansi-codes.md
#
class DLogFormatter(logging.Formatter):
    FORMAT_FULL  = '%(asctime)s: %(levelname)3.3s - %(name)s%(message)s'
    FORMAT_SHORT = '%(levelname)3.3s%(message)s'
    RESET  = "\x1b[0m"

    LTGREY = "\x1b[38;5;243m"
    GREY   = "\x1b[38;5;238m"
    YELLOW = "\x1b[38;5;172m"
    GREEN  = "\x1b[38;5;22m"
    ORANGE = "\x1b[38;5;202m"
    PINK   = "\x1b[38;5;133m"
    RED    = "\x1b[38;5;124m"
    BLUE   = "\x1b[38;5;24m"

    FORMATS_FULL = {
        VOMIT:            PINK   + FORMAT_FULL + RESET,
        logging.DEBUG:    LTGREY + FORMAT_FULL + RESET,
        logging.INFO:     BLUE   + FORMAT_FULL + RESET,
        NOTICE:           RESET  + FORMAT_FULL + RESET,
        logging.WARNING:  YELLOW + FORMAT_FULL + RESET,
        logging.ERROR:    ORANGE + FORMAT_FULL + RESET,
        logging.CRITICAL: RED    + FORMAT_FULL + RESET
    }

    FORMATS_SHORT = {
        VOMIT:            PINK   + FORMAT_SHORT + RESET,
        logging.DEBUG:    LTGREY + FORMAT_SHORT + RESET,
        logging.INFO:     BLUE   + FORMAT_SHORT + RESET,
        NOTICE:           RESET  + FORMAT_SHORT + RESET,
        logging.WARNING:  YELLOW + FORMAT_SHORT + RESET,
        logging.ERROR:    ORANGE + FORMAT_SHORT + RESET,
        logging.CRITICAL: RED    + FORMAT_SHORT + RESET
    }

    LEVEL = NOTICE
    PREFIX = ' :: '

    @classmethod
    def prefix(cls, tag='()', usetag: bool = False):
        tag = tag if tag else ''

        if cls.LEVEL < NOTICE:
            return  (tag if usetag else '') + cls.PREFIX

        return (tag if usetag else '') + cls.PREFIX


    def __init__(self, level):
        super().__init__()
        self.LEVEL = logging.getLevelNamesMapping().get(level, NOTICE)

    def format(self, record):
        if self.LEVEL < NOTICE:
            if DLog.COLORED_LOGS:
                log_fmt = self.FORMATS_FULL.get(record.levelno)
                formatter = logging.Formatter(log_fmt)
            else:
                formatter = logging.Formatter(self.FORMAT_FULL)
        else:
            if DLog.COLORED_LOGS:
                log_fmt = self.FORMATS_SHORT.get(record.levelno)
                formatter = logging.Formatter(log_fmt)
            else:
                formatter = logging.Formatter(self.FORMAT_SHORT)

        return formatter.format(record)

def isDebug() -> bool:
    """
    Check if the current process is running under a debugger.

    Detects if the Python process is being executed within a debugger by checking sys.gettrace().

    Returns:
        bool: True if running under debugger, False otherwise.

    Examples:
        >>> if isDebug():
        ...     print("Running in debug mode")
    """
    result = False

    if (gettrace := getattr(sys, 'gettrace', None)):
        if gettrace():
            result = True

    return result


def mapDefaultLogLevel(level: str | int = DEFAULT_LOG_LEVEL) -> int:
    """
    Map and normalize log levels, with debugger detection.

    Converts string level names to integer levels. If running under a debugger,
    returns logging.DEBUG (unless VOMIT level is requested) for more verbose output.

    Args:
        level (str | int, optional): Log level as integer or string name ('DEBUG', 'INFO', etc).
                                     Default is NOTICE level.

    Returns:
        int: Integer logging level. Will be DEBUG if under debugger unless level is VOMIT.

    Examples:
        >>> mapDefaultLogLevel('INFO')
        20
        >>> mapDefaultLogLevel(logging.WARNING)
        30
    """
    if isinstance(level, str):
        level = logging.getLevelNamesMapping().get(level, DEFAULT_LOG_LEVEL)

    # force to debug if running in debugger, unless request is to vomit
    if isDebug():
        return level if level == VOMIT else logging.DEBUG

    return level


def funcName(n: int = 0) -> str:
    """
    Get the name and line number of the calling function.

    Retrieves information about the calling function using stack introspection.
    Used for logging to show where log messages are emitted from.

    Args:
        n (int, optional): Stack depth offset. 0 = immediate caller, 1 = caller's caller, etc.
                          Default is 0.

    Returns:
        str: Function name and line number in format 'function_name.line_number'.

    Examples:
        >>> funcName()  # Returns something like 'my_function.42'
        'my_function.42'
    """
    frame = sys._getframe(n+1)
    info = getframeinfo(frame)
    fname = frame.f_code.co_name
    if fname == '<module>':
        fname = pathlib.Path(info.filename).name
    result = fname + '.{}'.format(info.lineno)
    return result


def configLogger(logger: logging.Logger, level: int = DEFAULT_LOG_LEVEL) -> None:
    """
    Configure a logger with standard PyKit formatting and level.

    Sets up a logger with:
    - stdout stream handler
    - DLogFormatter with color support
    - Appropriate log level

    Args:
        logger (logging.Logger): Logger instance to configure.
        level (int, optional): Initial log level. Default is NOTICE.

    Returns:
        None

    Examples:
        >>> logger = logging.getLogger('myapp')
        >>> configLogger(logger, logging.INFO)
    """
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(DLogFormatter(level))
    logger.handlers.clear()
    logger.addHandler(handler)
    level = mapDefaultLogLevel(level)
    logger.setLevel(level)


def getLogger(name: str, level: int = logging.NOTSET) -> logging.Logger:
    """
    Get or create a named logger instance.

    Returns a DLog instance (PyKit's enhanced logger) with the given name.
    Each logger is configured with a handler and formatter on first access.

    Args:
        name (str): Name for the logger (typically module or component name).
        level (int, optional): Initial log level. Default is NOTSET (inherits from parent).

    Returns:
        logging.Logger: A DLog instance configured for the given name.

    Examples:
        >>> import pykit
        >>> logger = pykit.getLogger('mymodule')
        >>> logger.i('Info message')
    """
    # Ensure DLog is the logger class
    if logging.getLoggerClass() != DLog:
        logging.setLoggerClass(DLog)

    logger: DLog = logging.getLogger(name)

    # Configure logger with handler/formatter if not yet configured
    # Use getattr for safety - Python's RootLogger doesn't have _configured
    if not getattr(logger, '_configured', False):
        config_level = level if level != logging.NOTSET else DEFAULT_LOG_LEVEL
        configLogger(logger, config_level)
        logger._configured = True

    return logger


def setRootLogger(name: str = 'INIT', level: int = DEFAULT_LOG_LEVEL) -> logging.Logger:
    """
    Initialize and configure the root PyKit logger.

    Sets up the global logging system by:
    - Registering DLog as the logger class for all loggers
    - Creating and configuring the root logger
    - Setting up color-formatted output to stdout

    Call this once at application startup before using getLogger().

    Args:
        name (str, optional): Name for the root logger. Default is 'INIT'.
        level (int, optional): Initial log level. Default is NOTICE.

    Returns:
        logging.Logger: The configured root DLog instance.

    Examples:
        >>> import pykit
        >>> root_logger = pykit.setRootLogger('MyApplication', pykit.NOTICE)
        >>> logger = pykit.getLogger('mymodule')
    """
    DLog.ROOT = None
    logger: DLog = getLogger(name, level)
    DLog.ROOT = logger
    return logger


def getRootLogger() -> logging.Logger:
    """
    Get the root PyKit logger instance.

    Returns:
        logging.Logger: The root DLog instance, or None if setRootLogger() hasn't been called.

    Examples:
        >>> root = getRootLogger()
        >>> if root:
        ...     root.i("Global log message")
    """
    return DLog.ROOT


def getLoggerDict() -> dict:
    """
    Get the dictionary of all active loggers.

    Returns a reference to the internal logger dictionary maintained by Python's logging module.

    Returns:
        dict: Dictionary of logger name -> logger instance mappings.

    Examples:
        >>> loggers = getLoggerDict()
        >>> for name in loggers:
        ...     print(f"Logger: {name}")
    """
    return logging.root.manager.loggerDict


class DLog(logging.Logger):
    """
    Enhanced Logger class extending logging.Logger with PyKit-specific features.

    DLog provides:
    - Convenience short-hand logging methods (c, e, w, n, i, d, v)
    - Method chaining for fluent interface
    - Thread-aware logging with thread ID tracking
    - Colored log output with ANSI codes
    - Custom log levels (VOMIT for super-verbose, NOTICE for between INFO and WARNING)
    - Automatic function name and line number logging at DEBUG level
    - Separator lines for visual log separation

    Class Attributes:
        SEPARATOR (str): Visual separator for log messages
        ROOT (DLog): Root logger instance for the hierarchy
        COLORED_LOGS (bool): Enable/disable ANSI color codes

    Examples:
        >>> import pykit
        >>> pykit.setRootLogger('myapp')
        >>> log = pykit.getLogger('module')
        >>> log.i('Info message').w('Warning').e('Error')
        >>> if log.is_enabled_for_debug():
        ...     log.d('Debug message')
    """

    SEPARATOR = '---------------------------------------------------------------------------'
    ROOT: DLog = None
    COLORED_LOGS: bool = True

    @classmethod
    def noColoredLogs(cls) -> None:
        """
        Disable ANSI color codes in log output.

        Useful when piping logs to files or systems that don't support ANSI colors.

        Returns:
            None

        Examples:
            >>> DLog.noColoredLogs()
            >>> # All subsequent logs will be plain text without colors
        """
        cls.COLORED_LOGS = False

    def __init__(self, name: str) -> None:
        """
        Initialize a DLog instance.

        Args:
            name (str): Name for this logger.
        """
        self._thread_logger = False
        self._configured = False
        if DLog.ROOT is None:
            super().__init__(name)
            super().setLevel(DEFAULT_LOG_LEVEL)
        else:
            super().__init__(f'{DLog.ROOT.name}.{name}')

    def _log(self, level, msg: str, args, **kwargs):
        if not msg:
            return

        if self.isEnabledFor(level) and self.hasHandlers():
            pre = kwargs.get('pre_sep', None)
            post = kwargs.get('post_sep', None)
            if pre:
                kwargs.__delitem__('pre_sep')

            if post:
                kwargs.__delitem__('post_sep')

            prefix = ' :: '
            if self._thread_logger:
                prefix = DLogFormatter.prefix(f'[{threading.get_native_id()}]', True)
            elif self.getEffectiveLevel() < logging.INFO:
                prefix = DLogFormatter.prefix(f'({funcName(CALLER + 1)})', True)

            if pre:
                super()._log(level, prefix + DLog.SEPARATOR, args)

            super()._log(level, prefix + msg, args)

            if post:
                super()._log(level, prefix + DLog.SEPARATOR, args)

    def c(self, msg: str, *args, **kwargs) -> Self:
        """
        Log a CRITICAL level message.

        Args:
            msg (str): Message to log (supports % formatting).
            *args: Arguments for message formatting.
            **kwargs: Keyword arguments including 'pre_sep' and 'post_sep' for separator lines.

        Returns:
            Self: Returns self for method chaining.

        Examples:
            >>> log.c("Critical failure: %s", error_name)
            >>> log.c("System error").e("Another error")  # Chaining
        """
        self._log(logging.CRITICAL, msg, args, **kwargs)
        return self

    def e(self, msg: str, *args, **kwargs) -> Self:
        """
        Log an ERROR level message.

        Args:
            msg (str): Message to log (supports % formatting).
            *args: Arguments for message formatting.
            **kwargs: Keyword arguments including 'pre_sep' and 'post_sep' for separator lines.

        Returns:
            Self: Returns self for method chaining.

        Examples:
            >>> log.e("An error occurred: %s", error)
        """
        self._log(logging.ERROR, msg, args, **kwargs)
        return self

    def w(self, msg: str, *args, **kwargs) -> Self:
        """
        Log a WARNING level message.

        Args:
            msg (str): Message to log (supports % formatting).
            *args: Arguments for message formatting.
            **kwargs: Keyword arguments including 'pre_sep' and 'post_sep' for separator lines.

        Returns:
            Self: Returns self for method chaining.

        Examples:
            >>> log.w("Warning: deprecated function used")
        """
        self._log(logging.WARNING, msg, args, **kwargs)
        return self

    def n(self, msg: str, *args, **kwargs) -> Self:
        """
        Log a NOTICE level message (between INFO and WARNING).

        Args:
            msg (str): Message to log (supports % formatting).
            *args: Arguments for message formatting.
            **kwargs: Keyword arguments including 'pre_sep' and 'post_sep' for separator lines.

        Returns:
            Self: Returns self for method chaining.

        Examples:
            >>> log.n("Notice: operation completed")
        """
        self._log(NOTICE, msg, args, **kwargs)
        return self

    def i(self, msg: str, *args, **kwargs) -> Self:
        """
        Log an INFO level message.

        Args:
            msg (str): Message to log (supports % formatting).
            *args: Arguments for message formatting.
            **kwargs: Keyword arguments including 'pre_sep' and 'post_sep' for separator lines.

        Returns:
            Self: Returns self for method chaining.

        Examples:
            >>> log.i("Process started with %d items", count)
        """
        self._log(logging.INFO, msg, args, **kwargs)
        return self

    def d(self, msg: str, *args, **kwargs) -> Self:
        """
        Log a DEBUG level message with function name/line number.

        Args:
            msg (str): Message to log (supports % formatting).
            *args: Arguments for message formatting.
            **kwargs: Keyword arguments including 'pre_sep' and 'post_sep' for separator lines.

        Returns:
            Self: Returns self for method chaining.

        Examples:
            >>> log.d("Debug value: %r", value)
        """
        self._log(logging.DEBUG, msg, args, **kwargs)
        return self

    def v(self, msg: str, *args, **kwargs) -> Self:
        """
        Log a VOMIT level message (most verbose, super-debug).

        Args:
            msg (str): Message to log (supports % formatting).
            *args: Arguments for message formatting.
            **kwargs: Keyword arguments including 'pre_sep' and 'post_sep' for separator lines.

        Returns:
            Self: Returns self for method chaining.

        Examples:
            >>> log.v("Extremely detailed debug: %s", internal_state)
        """
        self._log(VOMIT, msg, args, **kwargs)
        return self

    def setLevel(self, level: int | str) -> Self:
        """
        Set the logger's level with method chaining.

        Args:
            level (int | str): Logging level as integer or string ('DEBUG', 'INFO', etc).

        Returns:
            Self: Returns self for method chaining.

        Examples:
            >>> log.setLevel(logging.DEBUG).d("Debug enabled")
        """
        super().setLevel(level)
        return self

    def set_thread_logger(self) -> None:
        """
        Enable thread ID tracking for this logger.

        When enabled, logs include the current thread ID in the output.

        Returns:
            None

        Examples:
            >>> log.set_thread_logger()
            >>> log.i("Message from thread")  # Will show [thread_id]
        """
        self._thread_logger = True

    def is_enabled_for_vomit(self) -> bool:
        """Check if VOMIT level logging is enabled."""
        return self.isEnabledFor(VOMIT)

    def is_enabled_for_debug(self) -> bool:
        """Check if DEBUG level logging is enabled."""
        return self.isEnabledFor(logging.DEBUG)

    def is_enabled_for_info(self) -> bool:
        """Check if INFO level logging is enabled."""
        return self.isEnabledFor(logging.INFO)

    def is_enabled_for_notice(self) -> bool:
        """Check if NOTICE level logging is enabled."""
        return self.isEnabledFor(NOTICE)

    def is_enabled_for_warning(self) -> bool:
        """Check if WARNING level logging is enabled."""
        return self.isEnabledFor(logging.WARNING)

    def is_enabled_for_error(self) -> bool:
        """Check if ERROR level logging is enabled."""
        return self.isEnabledFor(logging.ERROR)

    def pushLevel(self, level: int) -> None:
        """
        Temporarily change log level, saving current level for restoration.

        Saves the current level on a thread-safe stack and sets a new level.
        Use popLevel() to restore the previous level.

        Args:
            level (int): New log level to set.

        Returns:
            None

        Examples:
            >>> log.pushLevel(logging.DEBUG)
            >>> log.d("Debug enabled temporarily")
            >>> log.popLevel()  # Restore previous level
        """
        LEVEL_STACK.insert(0, self.level)
        self.setLevel(level)

    def popLevel(self) -> None:
        """
        Restore the previous log level from the level stack.

        Restores the level saved by the most recent pushLevel() call.

        Returns:
            None

        Examples:
            >>> log.pushLevel(logging.DEBUG)
            >>> log.i("Debugging")
            >>> log.popLevel()  # Back to previous level
        """
        if LEVEL_STACK:
            self.setLevel(LEVEL_STACK.pop(0))
