"""
Tests for model.py versioning system.

Covers:
- Single version processing
- Multiple versions in ascending order
- Version override (later versions override earlier)
- Pinned version limiting
"""

import pytest
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import ModelBase, JSONMeta


# ============================================================================
# TestVersionProcessing - Version Handling
# ============================================================================

class TestVersionProcessing:
    """Test version processing in ALLOWED_JSON_KEYS."""

    def test_single_version(self):
        """Single version processes correctly"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'name', 'cls': 'str'}]
            }

        assert hasattr(TestModel, '_name')

    def test_multiple_versions_processed(self):
        """Multiple versions all processed"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'v1key', 'cls': 'str'}],
                2: [{'key': 'v2key', 'cls': 'str'}],
                3: [{'key': 'v3key', 'cls': 'str'}]
            }

        assert hasattr(TestModel, '_v1key')
        assert hasattr(TestModel, '_v2key')
        assert hasattr(TestModel, '_v3key')

    def test_version_keys_all_present(self):
        """All attributes from all versions exist"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'a', 'cls': 'str'}],
                2: [{'key': 'b', 'cls': 'str'}],
                3: [{'key': 'c', 'cls': 'str'}]
            }

        model = TestModel(json={'a': 'val_a', 'b': 'val_b', 'c': 'val_c'})
        assert model.get_a() == 'val_a'
        assert model.get_b() == 'val_b'
        assert model.get_c() == 'val_c'

    def test_version_override_later_wins(self):
        """Later version overrides earlier version of same key"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'config', 'cls': 'str'}],
                2: [{'key': 'config', 'cls': 'int'}]  # Override with int
            }

        # Check metadata: version 2 should have won
        assert hasattr(TestModel, '_config__class')
        assert TestModel._config__class == 'int'

    def test_version_override_with_defaults(self):
        """Version override also overrides defaults"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'val', 'cls': 'str', 'default': 'v1_default'}],
                2: [{'key': 'val', 'cls': 'str', 'default': 'v2_default'}]
            }

        model = TestModel()
        # Version 2 default should win
        assert model.get_val() == 'v2_default'

    def test_large_version_numbers(self):
        """Large version numbers handled"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                10: [{'key': 'key1', 'cls': 'str'}],
                100: [{'key': 'key2', 'cls': 'str'}],
                1000: [{'key': 'key3', 'cls': 'str'}]
            }

        model = TestModel(json={'key1': 'v1', 'key2': 'v2', 'key3': 'v3'})
        assert model.get_key1() == 'v1'
        assert model.get_key2() == 'v2'
        assert model.get_key3() == 'v3'


# ============================================================================
# TestPinnedVersions - Version Pinning
# ============================================================================

class TestPinnedVersions:
    """Test pinned version behavior."""

    def test_pinned_stops_at_version(self):
        """Pinned version stops processing at specified version"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'pinned': 2,
                1: [{'key': 'v1', 'cls': 'str'}],
                2: [{'key': 'v2', 'cls': 'str'}],
                3: [{'key': 'v3', 'cls': 'str'}]
            }

        assert hasattr(TestModel, '_v1')
        assert hasattr(TestModel, '_v2')
        # v3 should NOT exist - pinned at 2
        assert not hasattr(TestModel, '_v3')

    def test_pinned_version_1(self):
        """Pinned at version 1 only processes version 1"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'pinned': 1,
                1: [{'key': 'v1', 'cls': 'str'}],
                2: [{'key': 'v2', 'cls': 'str'}]
            }

        assert hasattr(TestModel, '_v1')
        assert not hasattr(TestModel, '_v2')

    def test_pinned_allows_version_override_within_range(self):
        """Override works for versions within pinned range"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'pinned': 2,
                1: [{'key': 'val', 'cls': 'str'}],
                2: [{'key': 'val', 'cls': 'int'}],
                3: [{'key': 'val', 'cls': 'bool'}]
            }

        # Version 2 should be the latest processed (pinned=2)
        assert TestModel._val__class == 'int'

    def test_pinned_high_version_includes_all(self):
        """Pinned at high version includes all actual versions"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'pinned': 100,
                1: [{'key': 'v1', 'cls': 'str'}],
                2: [{'key': 'v2', 'cls': 'str'}],
                3: [{'key': 'v3', 'cls': 'str'}]
            }

        # All versions should be included since pinned=100 > 3
        assert hasattr(TestModel, '_v1')
        assert hasattr(TestModel, '_v2')
        assert hasattr(TestModel, '_v3')

    def test_pinned_zero(self):
        """Pinned at 0 processes no versions"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'pinned': 0,
                1: [{'key': 'v1', 'cls': 'str'}],
                2: [{'key': 'v2', 'cls': 'str'}]
            }

        # No versions should be processed
        assert not hasattr(TestModel, '_v1')
        assert not hasattr(TestModel, '_v2')


# ============================================================================
# TestVersionedDataModel - Realistic Versioned Schemas
# ============================================================================

class TestVersionedDataModel:
    """Test realistic versioned data schemas."""

    def test_api_schema_evolution(self):
        """Realistic API schema evolution across versions"""
        class APIModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'modules': 'pykit',
                1: [
                    {'key': 'id', 'cls': 'str'},
                    {'key': 'name', 'cls': 'str'}
                ],
                2: [
                    {'key': 'description', 'cls': 'str'},  # New in v2
                    {'key': 'tags', 'cls': 'list', 'valuecls': 'str'}  # New in v2
                ],
                3: [
                    {'key': 'metadata', 'cls': 'dict'}  # New in v3
                ]
            }

        model = APIModel(json={
            'id': '123',
            'name': 'test',
            'description': 'A test',
            'tags': ['api', 'v3'],
            'metadata': {'owner': 'alice'}
        })

        assert model.get_id() == '123'
        assert model.get_name() == 'test'
        assert model.get_description() == 'A test'
        assert model.get_tags() == ['api', 'v3']
        assert model.get_metadata() == {'owner': 'alice'}

    def test_backward_compatibility(self):
        """Old data works with newer schema"""
        class ConfigModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [
                    {'key': 'host', 'cls': 'str', 'default': 'localhost'},
                    {'key': 'port', 'cls': 'int', 'default': 8000}
                ],
                2: [
                    {'key': 'ssl', 'cls': 'bool', 'default': False}  # New in v2
                ]
            }

        # Old data without 'ssl'
        old_model = ConfigModel(json={'host': 'example.com', 'port': 9000})
        assert old_model.get_host() == 'example.com'
        assert old_model.get_port() == 9000
        assert old_model.get_ssl() is False  # Uses default
