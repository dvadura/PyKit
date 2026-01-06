"""
Shared test infrastructure for PyKit test suite.

Provides:
- Test data generators
- Pytest fixtures
- Validation helpers
- Common test model fixtures
"""

import pytest
import pathlib
import tempfile
import json
import sys

# Ensure Source is on path for imports
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import ModelBase, JSONMeta, getLogger, setRootLogger


# ============================================================================
# Test Data Generators
# ============================================================================

def create_test_model(allowed_keys: dict, base_class=None) -> type:
    """
    Create a ModelBase subclass with given ALLOWED_JSON_KEYS dynamically.

    Args:
        allowed_keys: Dictionary defining ALLOWED_JSON_KEYS
        base_class: Optional base class to inherit from (must be ModelBase subclass)

    Returns:
        A new ModelBase class ready for testing
    """
    # Create the class dict
    class_dict = {
        'ALLOWED_JSON_KEYS': allowed_keys,
        '__module__': 'test_models'
    }

    # Create class directly using JSONMeta metaclass
    # We avoid using type() with metaclass= to prevent __init_subclass__ issues
    if base_class:
        # Use direct metaclass call
        return JSONMeta('TestModel', (base_class, ModelBase), class_dict)
    else:
        return JSONMeta('TestModel', (ModelBase,), class_dict)


def inline_json5(data: dict) -> str:
    """
    Convert Python dict to JSON5 string for testing.

    Uses standard JSON format which is valid JSON5.

    Args:
        data: Python dictionary

    Returns:
        JSON5 string representation
    """
    return json.dumps(data)


# ============================================================================
# Pytest Fixtures
# ============================================================================

@pytest.fixture
def temp_json_file(tmp_path):
    """
    Factory fixture to create temporary .json5 files.

    Usage:
        path = temp_json_file('config.json5', '{"key": "value"}')

    Args:
        tmp_path: pytest tmp_path fixture

    Returns:
        Callable that creates temp files and returns their paths
    """
    def _create_file(filename: str, content: str) -> str:
        file_path = tmp_path / filename
        file_path.write_text(content)
        return str(file_path)
    return _create_file


@pytest.fixture
def model_temp_dir(tmp_path, monkeypatch):
    """
    Configure ModelBase.TEMPLATEDIR for temp testing.

    Sets TEMPLATEDIR to a temp directory and cleans up after test.

    Args:
        tmp_path: pytest tmp_path fixture
        monkeypatch: pytest monkeypatch fixture

    Returns:
        pathlib.Path to the template directory
    """
    templates_dir = tmp_path / 'templates'
    templates_dir.mkdir()
    monkeypatch.setattr(ModelBase, 'TEMPLATEDIR', str(templates_dir))
    return templates_dir


@pytest.fixture(autouse=True)
def setup_test_logging():
    """
    Initialize pykit logger for all tests.

    Automatically runs before each test to ensure clean logging state.
    """
    # Set root logger for tests
    try:
        setRootLogger('TEST')
    except Exception:
        # If logging setup fails, continue anyway
        pass
    yield
    # Cleanup happens automatically after test


@pytest.fixture
def simple_model_class():
    """
    Create a simple test model with primitive types only.

    Returns:
        ModelBase subclass with name (str), count (int), active (bool)
    """
    return create_test_model({
        'modules': 'pykit',
        1: [
            {'key': 'name', 'cls': 'str', 'default': None},
            {'key': 'count', 'cls': 'int', 'default': 0},
            {'key': 'active', 'cls': 'bool', 'default': False}
        ]
    })


@pytest.fixture
def collection_model_class():
    """
    Create a test model with list and dict collections.

    Returns:
        ModelBase subclass with items (list[str]), config (dict[str, str])
    """
    return create_test_model({
        'modules': 'pykit',
        1: [
            {'key': 'items', 'cls': 'list', 'valuecls': 'str', 'default': []},
            {'key': 'config', 'cls': 'dict', 'valuecls': 'str', 'default': {}}
        ]
    })


# ============================================================================
# Validation Helpers
# ============================================================================

def assert_model_has_attribute(model, key, expected_type=None, expected_value=None):
    """
    Validate that a model has an attribute with expected type/value.

    Args:
        model: ModelBase instance to check
        key: Attribute key name (will check _key)
        expected_type: Optional type to validate against
        expected_value: Optional value to validate against

    Raises:
        AssertionError if validation fails
    """
    private_key = f'_{key}'
    assert hasattr(model, private_key), f"Model missing attribute {private_key}"

    value = getattr(model, private_key)

    if expected_type is not None:
        assert isinstance(value, expected_type), \
            f"Expected type {expected_type.__name__}, got {type(value).__name__}"

    if expected_value is not None:
        assert value == expected_value, \
            f"Expected value {expected_value!r}, got {value!r}"


def assert_getter_setter_works(model, key, test_value):
    """
    Validate that getter/setter for an attribute work correctly.

    Args:
        model: ModelBase instance to test
        key: Attribute key name
        test_value: Value to set and verify

    Raises:
        AssertionError if getter/setter doesn't work
    """
    getter = f'get_{key}'
    setter = f'set_{key}'

    assert hasattr(model, getter), f"Missing getter {getter}"
    assert hasattr(model, setter), f"Missing setter {setter}"

    # Call setter
    getattr(model, setter)(test_value)

    # Call getter and verify
    result = getattr(model, getter)()
    assert result == test_value, \
        f"Getter returned {result!r}, expected {test_value!r}"


def assert_model_fields(model, **expected_fields):
    """
    Validate multiple fields at once.

    Args:
        model: ModelBase instance to check
        **expected_fields: Keyword args of key=expected_value pairs

    Raises:
        AssertionError if any field doesn't match
    """
    for key, expected_value in expected_fields.items():
        assert_model_has_attribute(model, key, expected_value=expected_value)


def assert_attribute_accessible_all_ways(model, key, expected_value):
    """
    Validate that an attribute is accessible via getter, private attr, and __getattr__.

    Args:
        model: ModelBase instance
        key: Attribute key name
        expected_value: Expected value via all access methods

    Raises:
        AssertionError if any access method fails
    """
    private_key = f'_{key}'
    getter = f'get_{key}'

    # Test private attribute access
    assert getattr(model, private_key) == expected_value, \
        f"Private attribute {private_key} access failed"

    # Test getter access
    assert getattr(model, getter)() == expected_value, \
        f"Getter {getter} access failed"

    # Test __getattr__ access
    assert getattr(model, key) == expected_value, \
        f"__getattr__ access via .{key} failed"
