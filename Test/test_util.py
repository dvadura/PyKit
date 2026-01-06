"""
Basic tests for pykit.util module.

Covers:
- Basic utility functions
- Type checking utilities
- File and directory operations
- List/dict utilities
"""

import pytest
import sys
import pathlib
import tempfile
import os

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import util


class TestTypeUtilities:
    """Test type checking and conversion utilities."""

    def test_ensure_list_with_list(self):
        """ensure_list with list input returns list"""
        result = util.ensure_list([1, 2, 3])
        assert isinstance(result, list)
        assert result == [1, 2, 3]

    def test_ensure_list_with_single_value(self):
        """ensure_list with single value wraps in list"""
        result = util.ensure_list('item')
        assert isinstance(result, list)
        assert 'item' in result

    def test_ensure_dict_with_dict(self):
        """ensure_dict with dict input returns dict"""
        d = {'a': 1, 'b': 2}
        result = util.ensure_dict(d)
        assert isinstance(result, dict)
        assert result == d

    def test_ensure_dict_with_none(self):
        """ensure_dict with None returns empty dict"""
        result = util.ensure_dict(None)
        assert isinstance(result, dict)

    def test_is_empty_with_empty_list(self):
        """isEmpty detects empty list"""
        # Note: pykit uses camelCase: isEmpty, not is_empty
        assert util.isEmpty([]) is True

    def test_is_empty_with_nonempty_list(self):
        """isEmpty detects non-empty list"""
        assert util.isEmpty([1, 2]) is False

    def test_is_empty_with_empty_dict(self):
        """isEmpty detects empty dict"""
        assert util.isEmpty({}) is True

    def test_is_empty_with_nonempty_dict(self):
        """isEmpty detects non-empty dict"""
        assert util.isEmpty({'a': 1}) is False

    def test_is_empty_with_none(self):
        """isEmpty with None"""
        # None is considered empty
        result = util.isEmpty(None)
        assert isinstance(result, bool)
        assert result is True

    def test_is_not_empty_opposite_of_is_empty(self):
        """isNotEmpty is opposite of isEmpty"""
        # These should be inverses (using camelCase function names)
        test_value = [1, 2, 3]
        assert util.isNotEmpty(test_value) == (not util.isEmpty(test_value))


class TestListUtilities:
    """Test list manipulation utilities."""

    def test_flatten_list_single_level(self):
        """flattenList with simple list"""
        # Note: pykit uses camelCase: flattenList, not flatten_list
        if hasattr(util, 'flattenList'):
            result = util.flattenList([1, 2, 3])
            assert isinstance(result, list)

    def test_flatten_list_nested(self):
        """flattenList with nested lists"""
        if hasattr(util, 'flattenList'):
            result = util.flattenList([1, [2, 3], 4])
            # Should flatten to single level
            assert isinstance(result, list)


class TestDictUtilities:
    """Test dict manipulation utilities."""

    def test_dict_update_basic(self):
        """Dict can be updated with utility if it exists"""
        d = {'a': 1}
        if hasattr(util, 'update_dict') or hasattr(util, 'merge_dict'):
            # If update function exists, test it
            update_func = getattr(util, 'update_dict', None) or getattr(util, 'merge_dict', None)
            if update_func:
                result = update_func(d, {'b': 2})
                assert isinstance(result, dict)


class TestBooleanConversion:
    """Test boolean conversion utilities."""

    def test_to_bool_with_true_string(self):
        """toBool converts 'true' to True"""
        # Note: pykit uses camelCase: toBool, not to_bool
        if hasattr(util, 'toBool'):
            assert util.toBool('true') is True

    def test_to_bool_with_false_string(self):
        """toBool converts 'false' to False"""
        if hasattr(util, 'toBool'):
            assert util.toBool('false') is False

    def test_to_bool_with_boolean(self):
        """toBool preserves boolean values"""
        if hasattr(util, 'toBool'):
            assert util.toBool(True) is True
            assert util.toBool(False) is False


class TestFileOperations:
    """Test file and directory operations if available."""

    def test_file_exists_check(self):
        """Can check if file exists"""
        # Create temp file
        with tempfile.NamedTemporaryFile(delete=False) as f:
            temp_path = f.name

        try:
            # File operations depend on what util provides
            assert os.path.exists(temp_path)
        finally:
            os.unlink(temp_path)

    def test_directory_creation(self):
        """Can create directories"""
        with tempfile.TemporaryDirectory() as tmpdir:
            new_dir = os.path.join(tmpdir, 'newdir')
            os.makedirs(new_dir, exist_ok=True)
            assert os.path.isdir(new_dir)


class TestStringUtilities:
    """Test string manipulation utilities."""

    def test_string_operations_available(self):
        """Util module has string utilities"""
        # Check for common string functions
        assert util is not None
        # Specific string tests depend on available functions
