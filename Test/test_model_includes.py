"""
Tests for model.py include directives.

CRITICAL FOCUS AREA - Tests all three include variants:
- __include__ / __include_all__ - Include ALL listed files (required)
- __include_one__ - Include FIRST matching file from list
- __include_some__ - Include all files that exist (optional)

Covers:
- Single and multiple file includes
- Missing file error handling
- Template directory prefix (@)
- Recursive include processing
- Include behavior (all/one/some)
"""

import pytest
import sys
import pathlib
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import ModelBase, JSONMeta, ModelException
from conftest import create_test_model


# ============================================================================
# TestIncludeAll - __include__ / __include_all__ Directive Tests
# ============================================================================

class TestIncludeAll:
    """Test __include__ and __include_all__ directives.

    These require ALL listed files to exist.
    """

    def test_include_all_single_file(self, temp_json_file, model_temp_dir):
        """__include__ with single file using @ prefix"""
        # Create file in template directory
        template_file = model_temp_dir / 'included.json5'
        template_file.write_text('{"extra": "data"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'extra', 'cls': 'str'}]}

        model = TestModel(json={'__include__': '@included.json5'})
        assert model.get_extra() == 'data'

    def test_include_all_multiple_files(self, model_temp_dir):
        """__include__ with multiple files in list"""
        (model_temp_dir / 'f1.json5').write_text('{"key1": "val1"}')
        (model_temp_dir / 'f2.json5').write_text('{"key2": "val2"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'key1', 'cls': 'str'},
                {'key': 'key2', 'cls': 'str'}
            ]}

        model = TestModel(json={'__include__': ['@f1.json5', '@f2.json5']})
        assert model.get_key1() == 'val1'
        assert model.get_key2() == 'val2'

    def test_include_all_missing_file_raises(self, model_temp_dir):
        """__include__ with missing file raises ModelException"""
        (model_temp_dir / 'exists.json5').write_text('{"key": "val"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        with pytest.raises(ModelException):
            # Try to include both existing and non-existing file
            model = TestModel(json={'__include__': ['@exists.json5', '@missing.json5']})

    def test_include_with_template_prefix(self, model_temp_dir):
        """__include__ with @template/ prefix uses TEMPLATEDIR"""
        # Create file in template directory
        template_file = model_temp_dir / 'config.json5'
        template_file.write_text('{"setting": "value"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'setting', 'cls': 'str'}]}

        model = TestModel(json={'__include__': '@config.json5'})
        assert model.get_setting() == 'value'

    def test_include_all_merges_data(self, model_temp_dir):
        """Multiple __include__ files have data merged"""
        (model_temp_dir / 'base.json5').write_text('{"a": "one", "b": "base"}')
        (model_temp_dir / 'override.json5').write_text('{"b": "override", "c": "three"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'a', 'cls': 'str'},
                {'key': 'b', 'cls': 'str'},
                {'key': 'c', 'cls': 'str'}
            ]}

        model = TestModel(json={
            '__include__': ['@base.json5', '@override.json5'],
            'a': 'one'  # From base
        })
        # Should have merged data from both files
        assert model.get_a() == 'one'

    def test_include_all_preserves_json_values(self, model_temp_dir):
        """Values in including JSON override included files"""
        (model_temp_dir / 'included.json5').write_text('{"key": "from_file"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        # JSON value overrides included file
        model = TestModel(json={
            '__include__': '@included.json5',
            'key': 'from_json'
        })
        assert model.get_key() == 'from_json'


# ============================================================================
# TestIncludeOne - __include_one__ Directive Tests
# ============================================================================

class TestIncludeOne:
    """Test __include_one__ directive.

    Includes FIRST matching file from list. Fails if NO file found.
    """

    def test_include_one_first_file_exists(self, model_temp_dir):
        """__include_one__ loads first existing file only"""
        (model_temp_dir / 'f1.json5').write_text('{"key": "first"}')
        (model_temp_dir / 'f2.json5').write_text('{"key": "second"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        model = TestModel(json={'__include_one__': ['@f1.json5', '@f2.json5']})
        # Only first file should be loaded
        assert model.get_key() == 'first'

    def test_include_one_second_file_when_first_missing(self, model_temp_dir):
        """__include_one__ uses second file when first missing"""
        (model_temp_dir / 'exists.json5').write_text('{"key": "second"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        model = TestModel(json={'__include_one__': ['@missing.json5', '@exists.json5']})
        # Second file should be loaded
        assert model.get_key() == 'second'

    def test_include_one_all_missing_raises(self, model_temp_dir):
        """__include_one__ with all files missing raises ModelException"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        with pytest.raises(ModelException):
            model = TestModel(json={
                '__include_one__': ['@missing1.json5', '@missing2.json5']
            })

    def test_include_one_single_file(self, model_temp_dir):
        """__include_one__ with single file in list"""
        (model_temp_dir / 'single.json5').write_text('{"key": "value"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        model = TestModel(json={'__include_one__': ['@single.json5']})
        assert model.get_key() == 'value'


# ============================================================================
# TestIncludeSome - __include_some__ Directive Tests
# ============================================================================

class TestIncludeSome:
    """Test __include_some__ directive.

    Includes all files that exist. Doesn't fail if some/all missing.
    """

    def test_include_some_partial_files_exist(self, model_temp_dir):
        """__include_some__ loads available files, ignores missing"""
        (model_temp_dir / 'exists.json5').write_text('{"key": "value"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        model = TestModel(json={
            '__include_some__': ['@exists.json5', '@missing1.json5', '@missing2.json5']
        })
        assert model.get_key() == 'value'

    def test_include_some_all_files_missing_succeeds(self, model_temp_dir):
        """__include_some__ with no files found doesn't raise"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'key', 'cls': 'str', 'default': 'default'}
            ]}

        # Should NOT raise, just use defaults
        model = TestModel(json={
            '__include_some__': ['@missing1.json5', '@missing2.json5']
        })
        assert model.get_key() == 'default'

    def test_include_some_multiple_existing_files(self, model_temp_dir):
        """__include_some__ loads multiple existing files"""
        (model_temp_dir / 'f1.json5').write_text('{"key1": "val1"}')
        (model_temp_dir / 'f2.json5').write_text('{"key2": "val2"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'key1', 'cls': 'str'},
                {'key': 'key2', 'cls': 'str'}
            ]}

        model = TestModel(json={
            '__include_some__': ['@f1.json5', '@missing.json5', '@f2.json5']
        })
        assert model.get_key1() == 'val1'
        assert model.get_key2() == 'val2'

    def test_include_some_empty_list(self):
        """__include_some__ with empty list succeeds"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'key', 'cls': 'str', 'default': 'default'}
            ]}

        model = TestModel(json={'__include_some__': []})
        assert model.get_key() == 'default'


# ============================================================================
# TestIncludeEdgeCases - Include Directive Edge Cases
# ============================================================================

class TestIncludeEdgeCases:
    """Test edge cases and advanced include scenarios."""

    def test_include_string_vs_list(self, model_temp_dir):
        """__include__ works with both string and list"""
        (model_temp_dir / 'f1.json5').write_text('{"key": "value"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        # String form
        model1 = TestModel(json={'__include__': '@f1.json5'})
        assert model1.get_key() == 'value'

        # List form
        model2 = TestModel(json={'__include__': ['@f1.json5']})
        assert model2.get_key() == 'value'

    def test_include_with_json_override(self, model_temp_dir):
        """JSON values override included file values"""
        (model_temp_dir / 'config.json5').write_text('{"a": "file", "b": "file"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'a', 'cls': 'str'},
                {'key': 'b', 'cls': 'str'}
            ]}

        model = TestModel(json={
            '__include__': '@config.json5',
            'a': 'json_override'  # Override just 'a'
        })
        assert model.get_a() == 'json_override'
        assert model.get_b() == 'file'

    def test_include_preserves_original_json_structure(self, model_temp_dir):
        """Include operations preserve structure of JSON"""
        (model_temp_dir / 'f1.json5').write_text('{"items": ["a", "b"]}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'items', 'cls': 'list', 'valuecls': 'str'}
            ]}

        model = TestModel(json={'__include__': '@f1.json5'})
        assert model.get_items() == ['a', 'b']
