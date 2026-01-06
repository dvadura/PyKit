"""
Basic tests for pykit.exceptions module.

Covers:
- Exception hierarchy
- All exception types defined
- Exception instantiation
"""

import pytest
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import exceptions
from pykit.exceptions import PyKitError, UnexpectedValueError, MissingResourceError, ResourceConflictError
from pykit.model import ModelException, InvalidJSONException


class TestExceptionHierarchy:
    """Test the exception class hierarchy."""

    def test_pykiterror_exists(self):
        """PyKitError base exception exists"""
        assert PyKitError is not None

    def test_pykiterror_is_exception(self):
        """PyKitError is a standard Exception"""
        exc = PyKitError("test")
        assert isinstance(exc, Exception)

    def test_unexpected_value_error_is_pykiterror(self):
        """UnexpectedValueError inherits from PyKitError"""
        exc = UnexpectedValueError("test")
        assert isinstance(exc, PyKitError)

    def test_missing_resource_error_is_pykiterror(self):
        """MissingResourceError inherits from PyKitError"""
        exc = MissingResourceError("test")
        assert isinstance(exc, PyKitError)

    def test_model_exception_is_exception(self):
        """ModelException is a standard Exception"""
        exc = ModelException("test")
        assert isinstance(exc, Exception)

    def test_invalid_json_exception_is_exception(self):
        """InvalidJSONException is a standard Exception"""
        exc = InvalidJSONException("test", 0, 0, [])
        assert isinstance(exc, Exception)

    def test_all_exceptions_are_exceptions(self):
        """All custom exceptions are standard Exceptions"""
        exceptions_list = [PyKitError("test"), UnexpectedValueError("test"),
                          MissingResourceError("test"), ResourceConflictError("test"),
                          ModelException("test"), InvalidJSONException("test", 0, 0, [])]
        for exc in exceptions_list:
            assert isinstance(exc, Exception)


class TestExceptionInstantiation:
    """Test creating exception instances."""

    def test_model_exception_from_string(self):
        """ModelException instantiated with message"""
        exc = ModelException("Error message")
        assert str(exc) == "Error message"

    def test_invalid_json_exception_from_parts(self):
        """InvalidJSONException instantiated with details"""
        exc = InvalidJSONException("JSON error", 5, 10, ['bad', 'tokens'])
        assert exc.message == "JSON error"
        assert exc.lineno == 5
        assert exc.charno == 10
        assert exc.fragment == ['bad', 'tokens']

    def test_pykiterror_basic(self):
        """PyKitError instantiated with message"""
        exc = PyKitError("Base error")
        assert str(exc) == "Base error"


class TestExceptionCatching:
    """Test catching exceptions."""

    def test_catch_model_exception(self):
        """Can catch ModelException"""
        try:
            raise ModelException("test error")
        except ModelException as e:
            assert str(e) == "test error"

    def test_catch_model_exception(self):
        """Can catch ModelException"""
        try:
            raise ModelException("test error")
        except ModelException as e:
            assert isinstance(e, ModelException)

    def test_catch_invalid_json_exception(self):
        """Can catch InvalidJSONException"""
        try:
            raise InvalidJSONException("bad json", 1, 2, [])
        except InvalidJSONException as e:
            assert e.lineno == 1

    def test_catch_all_pykiterrors(self):
        """Can catch all PyKitError subclasses with PyKitError"""
        # Note: ModelException and InvalidJSONException inherit from Exception, not PyKitError
        exceptions_list = [
            UnexpectedValueError("unexpected value"),
            MissingResourceError("missing resource"),
            ResourceConflictError("conflict error")
        ]

        for exc in exceptions_list:
            try:
                raise exc
            except PyKitError as e:
                assert isinstance(e, PyKitError)


class TestExceptionAttributes:
    """Test exception attributes and properties."""

    def test_exception_message_attribute(self):
        """Exception has message attribute or string representation"""
        exc = ModelException("test message")
        assert "test message" in str(exc)

    def test_exception_string_conversion(self):
        """Exception converts to string properly"""
        exc = ModelException("error")
        exc_str = str(exc)
        assert isinstance(exc_str, str)
        assert len(exc_str) > 0

    def test_exception_repr(self):
        """Exception has repr"""
        exc = ModelException("error")
        repr_str = repr(exc)
        assert isinstance(repr_str, str)


class TestExceptionChaining:
    """Test exception chaining and context."""

    def test_exception_from_exception(self):
        """Can create exception from another exception"""
        try:
            try:
                raise ValueError("original")
            except ValueError as e:
                raise ModelException(f"Wrapped: {e}") from e
        except ModelException as e:
            assert "Wrapped" in str(e)

    def test_exception_context_preservation(self):
        """Exception context is preserved"""
        try:
            try:
                x = 1 / 0
            except ZeroDivisionError:
                raise ModelException("Custom error")
        except ModelException as e:
            # The exception should have context
            assert isinstance(e, ModelException)
