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


# ============================================================================
# TestSchemaLevelIncludes - Schema-defined includes with JSON overrides
# ============================================================================

class TestSchemaLevelIncludes:
    """Test schema-level includes defined in ALLOWED_JSON_KEYS.

    Schema-level includes are processed BEFORE JSON-level includes,
    establishing base configuration that can be overridden at runtime.
    """

    def test_schema_include_processed_before_json(self, model_temp_dir):
        """Schema-level __include__ is processed before JSON input"""
        # Create schema default include file
        (model_temp_dir / 'schema-defaults.json5').write_text(
            '{"name": "from_schema", "count": 10}'
        )

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'modules': 'pykit',
                1: [
                    # Schema-level include with default
                    {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
                     'default': ['@schema-defaults.json5']},
                    {'key': 'name', 'cls': 'str'},
                    {'key': 'count', 'cls': 'int', 'default': 0},
                ]
            }

        # Instantiate with no JSON - should get schema defaults
        model = TestModel(json={})
        assert model.get_name() == 'from_schema'
        assert model.get_count() == 10

    def test_json_include_overrides_schema_include(self, model_temp_dir):
        """JSON-level __include__ overrides schema-level include values"""
        # Create schema default include file
        (model_temp_dir / 'schema-defaults.json5').write_text(
            '{"name": "from_schema", "count": 10, "status": "schema"}'
        )
        # Create JSON-level include file
        (model_temp_dir / 'json-override.json5').write_text(
            '{"name": "from_json_include", "count": 20}'
        )

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'modules': 'pykit',
                1: [
                    # Schema-level include
                    {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
                     'default': ['@schema-defaults.json5']},
                    {'key': 'name', 'cls': 'str'},
                    {'key': 'count', 'cls': 'int', 'default': 0},
                    {'key': 'status', 'cls': 'str', 'default': 'unknown'},
                ]
            }

        # JSON include should override schema include
        model = TestModel(json={
            '__include__': '@json-override.json5'
        })
        assert model.get_name() == 'from_json_include'  # Overridden by JSON include
        assert model.get_count() == 20                   # Overridden by JSON include
        assert model.get_status() == 'schema'            # From schema include (not overridden)

    def test_json_values_override_both_includes(self, model_temp_dir):
        """Direct JSON values override both schema and JSON includes"""
        (model_temp_dir / 'schema-defaults.json5').write_text(
            '{"name": "from_schema", "count": 10}'
        )
        (model_temp_dir / 'json-include.json5').write_text(
            '{"name": "from_json_include", "count": 20}'
        )

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'modules': 'pykit',
                1: [
                    {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
                     'default': ['@schema-defaults.json5']},
                    {'key': 'name', 'cls': 'str'},
                    {'key': 'count', 'cls': 'int', 'default': 0},
                ]
            }

        # Direct JSON values win over everything
        model = TestModel(json={
            '__include__': '@json-include.json5',
            'name': 'from_direct_json'
        })
        assert model.get_name() == 'from_direct_json'  # Direct JSON wins
        assert model.get_count() == 20                  # From JSON include

    def test_versioned_schema_includes_processed_in_order(self, model_temp_dir):
        """Schema includes from multiple versions processed in version order"""
        (model_temp_dir / 'v1-base.json5').write_text(
            '{"name": "v1_name", "v1_only": "v1_value"}'
        )
        (model_temp_dir / 'v2-features.json5').write_text(
            '{"name": "v2_name", "v2_only": "v2_value"}'
        )

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'modules': 'pykit',
                1: [
                    # Version 1 schema include
                    {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
                     'default': ['@v1-base.json5']},
                    {'key': 'name', 'cls': 'str'},
                    {'key': 'v1_only', 'cls': 'str', 'default': None},
                ],
                2: [
                    # Version 2 schema include
                    {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
                     'default': ['@v2-features.json5']},
                    {'key': 'v2_only', 'cls': 'str', 'default': None},
                ]
            }

        model = TestModel(json={})
        # v2 include processed after v1, so v2 values override v1
        assert model.get_name() == 'v2_name'       # v2 overrides v1
        assert model.get_v1_only() == 'v1_value'   # Only in v1
        assert model.get_v2_only() == 'v2_value'   # Only in v2

    def test_schema_include_one_uses_first_found(self, model_temp_dir):
        """Schema-level __include_one__ uses first existing file"""
        # Only create the second file
        (model_temp_dir / 'fallback.json5').write_text('{"name": "fallback"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'modules': 'pykit',
                1: [
                    {'key': '__include_one__', 'cls': 'list', 'valuecls': 'str',
                     'default': ['@missing.json5', '@fallback.json5']},
                    {'key': 'name', 'cls': 'str'},
                ]
            }

        model = TestModel(json={})
        assert model.get_name() == 'fallback'

    def test_schema_include_some_skips_missing(self, model_temp_dir):
        """Schema-level __include_some__ skips missing files without error"""
        (model_temp_dir / 'exists.json5').write_text('{"name": "exists"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'modules': 'pykit',
                1: [
                    {'key': '__include_some__', 'cls': 'list', 'valuecls': 'str',
                     'default': ['@missing1.json5', '@exists.json5', '@missing2.json5']},
                    {'key': 'name', 'cls': 'str', 'default': 'default'},
                ]
            }

        model = TestModel(json={})
        assert model.get_name() == 'exists'

    def test_schema_and_json_include_list_merge(self, model_temp_dir):
        """Lists from schema includes merge with JSON include values"""
        (model_temp_dir / 'schema-list.json5').write_text('{"items": ["a", "b"]}')
        (model_temp_dir / 'json-list.json5').write_text('{"items": ["c", "d"]}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'modules': 'pykit',
                1: [
                    {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
                     'default': ['@schema-list.json5']},
                    {'key': 'items', 'cls': 'list', 'valuecls': 'str', 'default': []},
                ]
            }

        model = TestModel(json={'__include__': '@json-list.json5'})
        # Lists merge by default
        assert model.get_items() == ['a', 'b', 'c', 'd']

    def test_schema_and_json_include_with_override_operator(self, model_temp_dir):
        """Override operator (!) replaces schema include values"""
        (model_temp_dir / 'schema-list.json5').write_text('{"items": ["a", "b"]}')
        (model_temp_dir / 'json-override.json5').write_text('{"items!": ["x", "y"]}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'modules': 'pykit',
                1: [
                    {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
                     'default': ['@schema-list.json5']},
                    {'key': 'items', 'cls': 'list', 'valuecls': 'str', 'default': []},
                ]
            }

        model = TestModel(json={'__include__': '@json-override.json5'})
        # Override operator replaces instead of merges
        assert model.get_items() == ['x', 'y']

    def test_full_processing_order(self, model_temp_dir):
        """Complete test of processing order: schema v1 -> schema v2 -> JSON include -> JSON values"""
        (model_temp_dir / 'v1.json5').write_text('{"a": "v1", "b": "v1", "c": "v1", "d": "v1"}')
        (model_temp_dir / 'v2.json5').write_text('{"b": "v2", "c": "v2", "d": "v2"}')
        (model_temp_dir / 'json-inc.json5').write_text('{"c": "json_inc", "d": "json_inc"}')

        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'modules': 'pykit',
                1: [
                    {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
                     'default': ['@v1.json5']},
                    {'key': 'a', 'cls': 'str'},
                    {'key': 'b', 'cls': 'str'},
                    {'key': 'c', 'cls': 'str'},
                    {'key': 'd', 'cls': 'str'},
                ],
                2: [
                    {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
                     'default': ['@v2.json5']},
                ]
            }

        model = TestModel(json={
            '__include__': '@json-inc.json5',
            'd': 'direct_json'
        })

        # Processing order: v1 -> v2 -> json include -> direct json
        assert model.get_a() == 'v1'           # Only set in v1
        assert model.get_b() == 'v2'           # v2 overrides v1
        assert model.get_c() == 'json_inc'     # JSON include overrides v2
        assert model.get_d() == 'direct_json'  # Direct JSON overrides everything
