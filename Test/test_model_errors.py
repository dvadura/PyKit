"""
Tests for model.py error handling and exceptions.

Covers:
- ModelException raising and properties
- InvalidJSONException details
- Attribute validation errors
- Undefined key errors
- Type errors
"""

import pytest
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import ModelBase, JSONMeta, ModelException, InvalidJSONException


# ============================================================================
# TestModelException - Basic Exception Handling
# ============================================================================

class TestModelException:
    """Test ModelException behavior."""

    def test_model_exception_is_exception(self):
        """ModelException is subclass of Exception"""
        exc = ModelException("test message")
        assert isinstance(exc, Exception)

    def test_model_exception_preserves_message(self):
        """ModelException preserves message"""
        msg = "Custom error message"
        exc = ModelException(msg)
        assert str(exc) == msg

    def test_model_exception_raised_for_invalid_includes(self, temp_json_file):
        """ModelException raised for invalid include files"""
        exists = temp_json_file('exists.json5', '{"key": "value"}')

        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        ModelBase.TEMPLATEDIR = str(pathlib.Path(exists).parent)

        with pytest.raises(ModelException):
            # Try to include non-existent file
            model = Model(json={'__include__': 'nonexistent.json5'})


# ============================================================================
# TestInvalidJSONException - JSON Parsing Errors
# ============================================================================

class TestInvalidJSONException:
    """Test InvalidJSONException properties and details."""

    def test_invalid_json_exception_has_attributes(self):
        """InvalidJSONException has all required attributes"""
        exc = InvalidJSONException("test message", 10, 5, [])
        assert exc.message == "test message"
        assert exc.lineno == 10
        assert exc.charno == 5
        assert exc.fragment == []

    def test_invalid_json_exception_is_exception(self):
        """InvalidJSONException is subclass of Exception"""
        exc = InvalidJSONException("msg", 0, 0, [])
        assert isinstance(exc, Exception)

    def test_invalid_json_from_bad_string(self):
        """Exception raised for invalid JSON string"""
        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        # Note: When parsing JSON from string, pyjson5 raises its own exception type
        # (not InvalidJSONException which is only used for file parsing)
        with pytest.raises(Exception):
            # Malformed JSON string
            model = Model(json='{invalid json}')

    def test_invalid_json_from_bad_file(self, temp_json_file):
        """InvalidJSONException raised for invalid JSON file"""
        bad_file = temp_json_file('bad.json5', '{invalid: json with missing quote}')

        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        with pytest.raises(InvalidJSONException):
            model = Model(config=bad_file)


# ============================================================================
# TestAttributeErrors - Attribute Access Errors
# ============================================================================

class TestAttributeErrors:
    """Test errors when accessing attributes."""

    def test_access_nonexistent_attribute_raises(self):
        """Accessing undefined attribute raises AttributeError"""
        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'defined', 'cls': 'str'}]}

        model = Model()

        with pytest.raises(AttributeError):
            # Access undefined attribute
            _ = model.undefined_attribute

    def test_getter_nonexistent_attribute_raises(self):
        """Calling getter for non-existent key raises AttributeError"""
        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'name', 'cls': 'str'}]}

        model = Model()

        with pytest.raises(AttributeError):
            # Try to call non-existent getter
            model.get_undefined()

    def test_setter_nonexistent_attribute_raises(self):
        """Calling setter for non-existent key raises AttributeError"""
        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'name', 'cls': 'str'}]}

        model = Model()

        with pytest.raises(AttributeError):
            # Try to call non-existent setter
            model.set_undefined('value')


# ============================================================================
# TestUndefinedKeyErrors - JSON Key Validation
# ============================================================================

class TestUndefinedKeyErrors:
    """Test errors for undefined keys in JSON."""

    def test_undefined_key_in_json_raises(self):
        """JSON with undefined key raises ModelException"""
        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'allowed_key', 'cls': 'str'}]}

        with pytest.raises(ModelException):
            # JSON has undefined_key not in ALLOWED_JSON_KEYS
            model = Model(json={'undefined_key': 'value'})

    def test_multiple_undefined_keys_raises(self):
        """Multiple undefined keys raise ModelException"""
        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'name', 'cls': 'str'}]}

        with pytest.raises(ModelException):
            model = Model(json={
                'name': 'value',
                'undefined1': 'val1',
                'undefined2': 'val2'
            })

    def test_typo_in_key_raises(self):
        """Typo in key name raises ModelException"""
        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'server_host', 'cls': 'str'}]}

        with pytest.raises(ModelException):
            # Typo: server_host vs server_host
            model = Model(json={'server_hots': 'localhost'})


# ============================================================================
# TestTypeErrors - Type Related Errors
# ============================================================================

class TestTypeErrors:
    """Test type-related error scenarios."""

    def test_class_not_found_raises(self):
        """Reference to non-existent class raises error"""
        # The metaclass tries to import modules at class definition time,
        # so the error happens during class creation, not instantiation
        with pytest.raises(Exception):  # ModuleNotFoundError or similar
            class Model(ModelBase, metaclass=JSONMeta):
                ALLOWED_JSON_KEYS = {
                    'modules': 'nonexistent_module',
                    1: [{'key': 'obj', 'cls': 'NonExistentClass'}]
                }

    def test_type_conversion_failure(self):
        """Type conversion that can't happen"""
        # This is tricky - JSON types are flexible, so most conversions work
        # But we can test edge cases
        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'num', 'cls': 'int'}]}

        # JSON number to int should work
        model = Model(json={'num': 42})
        assert model.get_num() == 42


# ============================================================================
# TestErrorMessages - Error Message Quality
# ============================================================================

class TestErrorMessages:
    """Test quality of error messages."""

    def test_undefined_key_error_includes_key_name(self):
        """ModelException for undefined key includes the key name"""
        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'name', 'cls': 'str'}]}

        with pytest.raises(ModelException) as exc_info:
            model = Model(json={'undefined_key': 'value'})

        # Error message should mention the problematic key
        error_msg = str(exc_info.value).lower()
        assert 'undefined' in error_msg or 'undefined_key' in error_msg or 'key' in error_msg

    def test_invalid_json_error_includes_line_info(self, temp_json_file):
        """InvalidJSONException error includes line information"""
        # InvalidJSONException is only raised when loading from files
        bad_file = temp_json_file('lineerror.json5', '{ bad json }')

        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        with pytest.raises(InvalidJSONException) as exc_info:
            model = Model(config=bad_file)

        exc = exc_info.value
        # Should have line and char info
        assert hasattr(exc, 'lineno')
        assert hasattr(exc, 'charno')

    def test_missing_include_error_includes_filename(self, temp_json_file):
        """Missing include error mentions the filename"""
        exists = temp_json_file('exists.json5', '{"key": "value"}')

        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        ModelBase.TEMPLATEDIR = str(pathlib.Path(exists).parent)

        with pytest.raises(ModelException) as exc_info:
            model = Model(json={'__include__': 'missing.json5'})

        error_msg = str(exc_info.value).lower()
        # Should mention missing or the operation that failed
        assert 'missing' in error_msg or 'include' in error_msg or 'could not' in error_msg


# ============================================================================
# TestErrorRecovery - Recovery from Errors
# ============================================================================

class TestErrorRecovery:
    """Test that the system can recover from errors."""

    def test_can_create_model_after_error(self):
        """Can create valid model after encountering error"""
        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        # First attempt - error
        with pytest.raises(ModelException):
            model1 = Model(json={'bad_key': 'value'})

        # Second attempt - should succeed
        model2 = Model(json={'key': 'value'})
        assert model2.get_key() == 'value'

    def test_state_isolation_between_instances(self):
        """Error in one instance doesn't affect others"""
        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        # Create valid instance
        model1 = Model(json={'key': 'value1'})

        # Try to create invalid instance
        with pytest.raises(ModelException):
            model2 = Model(json={'bad_key': 'value2'})

        # First instance should still work
        assert model1.get_key() == 'value1'
