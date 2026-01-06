"""
PyKit exception hierarchy providing specific error types for library operations.

This module defines custom exception classes used throughout PyKit modules
to provide clear, specific error information for different failure scenarios.
"""

from __future__ import annotations

__all__ = ['PyKitError', 'UnexpectedValueError', 'MissingResourceError', 'ResourceConflictError']


class PyKitError(Exception):
    """
    Base exception class for all PyKit-specific errors.

    This is the base exception for the entire PyKit exception hierarchy.
    Catch this exception to handle any PyKit-specific error.

    Args:
        message (str): Descriptive error message.

    Examples:
        >>> try:
        ...     # Some PyKit operation
        ...     pass
        ... except PyKitError as e:
        ...     print(f"PyKit error occurred: {e}")
    """

    def __init__(self, message):
        super(PyKitError, self).__init__(message)


class UnexpectedValueError(PyKitError):
    """
    Exception raised when an unexpected or invalid value is encountered.

    This exception is raised when a function receives a value that is
    invalid, malformed, or in an unexpected state. Used for input validation
    and value checking.

    Args:
        message (str): Description of the unexpected value and what was expected.

    Examples:
        >>> raise UnexpectedValueError("Path is empty")
        >>> raise UnexpectedValueError(f"Expected integer, got {type(val).__name__}")
    """

    def __init__(self, message):
        super(UnexpectedValueError, self).__init__(message)


class MissingResourceError(PyKitError):
    """
    Exception raised when a required resource cannot be found or accessed.

    This exception is raised when:
    - A file or directory doesn't exist
    - A module or class cannot be imported
    - A required resource is unavailable
    - I/O operations fail (permission denied, disk full, etc)

    Args:
        message (str): Description of the missing or inaccessible resource.

    Examples:
        >>> raise MissingResourceError(f"Source file {path} does not exist")
        >>> raise MissingResourceError(f"Error writing to file {dst}: {error}")
    """

    def __init__(self, message):
        super(MissingResourceError, self).__init__(message)


class ResourceConflictError(PyKitError):
    """
    Exception raised when a resource exists in an unexpected state or conflicts.

    This exception is raised when:
    - A file is expected but a directory exists (or vice versa)
    - A resource path exists but is the wrong type
    - A requested operation conflicts with existing resources

    Args:
        message (str): Description of the resource conflict.

    Examples:
        >>> raise ResourceConflictError(f"Path {path} is a file, not a directory")
        >>> raise ResourceConflictError(f"Expected directory at {path}, but found file")
    """

    def __init__(self, message):
        super(ResourceConflictError, self).__init__(message)
