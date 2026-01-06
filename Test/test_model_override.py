"""
Tests for model.py override and merge behavior.

Covers:
- Override operator (key! suffix) - replaces values
- List default merge behavior (extends list)
- Dict default merge behavior (updates/merges dict)
"""

import pytest
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import ModelBase, JSONMeta
from conftest import create_test_model


# ============================================================================
# TestOverrideOperator - Override with ! Suffix
# ============================================================================

class TestOverrideOperator:
    """Test override operator (key!) behavior."""

    def test_override_string_value(self):
        """Override operator (!) replaces string value"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'text', 'cls': 'str', 'default': 'original'}]}

        # Override existing value with !
        model = TestModel(json={'text!': 'override'})
        assert model.get_text() == 'override'

    def test_override_numeric_value(self):
        """Override operator replaces numeric value"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'num', 'cls': 'int', 'default': 100}]}

        model = TestModel(json={'num!': 42})
        assert model.get_num() == 42

    def test_override_list_replaces_entirely(self):
        """Override operator replaces list entirely (doesn't extend)"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'items', 'cls': 'list', 'default': [1, 2, 3]}]}

        # Without override: would extend to [1,2,3,4,5]
        # With override: replaces with [4,5]
        model = TestModel(json={'items!': [4, 5]})
        assert model.get_items() == [4, 5]

    def test_override_dict_replaces_entirely(self):
        """Override operator replaces dict entirely (doesn't merge)"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'config', 'cls': 'dict', 'default': {'a': 1, 'b': 2}}
            ]}

        # Without override: would merge to {'a': 1, 'b': 2, 'c': 3}
        # With override: replaces with {'c': 3}
        model = TestModel(json={'config!': {'c': 3}})
        assert model.get_config() == {'c': 3}

    def test_override_with_none(self):
        """Override operator can set value to None"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'value', 'cls': 'str', 'default': 'default'}]}

        model = TestModel(json={'value!': None})
        assert model.get_value() is None

    def test_override_with_empty_list(self):
        """Override operator can set list to empty"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'items', 'cls': 'list', 'default': [1, 2, 3]}]}

        model = TestModel(json={'items!': []})
        assert model.get_items() == []

    def test_override_with_empty_dict(self):
        """Override operator can set dict to empty"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'config', 'cls': 'dict', 'default': {'a': 1}}
            ]}

        model = TestModel(json={'config!': {}})
        assert model.get_config() == {}


# ============================================================================
# TestListMerging - Default List Merge Behavior
# ============================================================================

class TestListMerging:
    """Test default list merging (extends without override)."""

    def test_list_extends_without_override(self):
        """List extends by default without override operator"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'items', 'cls': 'list', 'default': [1, 2]}]}

        model = TestModel(json={'items': [3, 4]})
        # Should extend: [1, 2] + [3, 4] = [1, 2, 3, 4]
        assert model.get_items() == [1, 2, 3, 4]

    def test_list_extends_with_typed_values(self):
        """Typed list extends correctly"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'names', 'cls': 'list', 'valuecls': 'str', 'default': ['alice']}
            ]}

        model = TestModel(json={'names': ['bob', 'charlie']})
        assert model.get_names() == ['alice', 'bob', 'charlie']

    def test_list_append_to_empty_default(self):
        """Appending to empty default list"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'items', 'cls': 'list', 'default': []}]}

        model = TestModel(json={'items': [1, 2, 3]})
        assert model.get_items() == [1, 2, 3]

    def test_list_extend_with_single_value(self):
        """Single value wrapped in list extends to list"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'items', 'cls': 'list', 'valuecls': 'str', 'default': ['a']}
            ]}

        # Single string wrapped in list and extended
        model = TestModel(json={'items': 'b'})
        assert model.get_items() == ['a', 'b']


# ============================================================================
# TestDictMerging - Default Dict Merge Behavior
# ============================================================================

class TestDictMerging:
    """Test default dict merging (updates without override)."""

    def test_dict_updates_without_override(self):
        """Dict updates by default without override operator"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'config', 'cls': 'dict', 'default': {'a': 1, 'b': 2}}
            ]}

        model = TestModel(json={'config': {'b': 3, 'c': 4}})
        # Should merge: {'a': 1, 'b': 2} updated with {'b': 3, 'c': 4}
        assert model.get_config() == {'a': 1, 'b': 3, 'c': 4}

    def test_dict_merge_typed_values(self):
        """Typed dict merges correctly"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'settings', 'cls': 'dict', 'valuecls': 'str',
                 'default': {'host': 'localhost', 'port': '8000'}}
            ]}

        model = TestModel(json={'settings': {'port': '9000', 'debug': 'true'}})
        # Merge should update 'port' and add 'debug'
        assert model.get_settings()['host'] == 'localhost'
        assert model.get_settings()['port'] == '9000'
        assert model.get_settings()['debug'] == 'true'

    def test_dict_merge_to_empty_default(self):
        """Merging into empty default dict"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'config', 'cls': 'dict', 'default': {}}]}

        model = TestModel(json={'config': {'a': 1, 'b': 2}})
        assert model.get_config() == {'a': 1, 'b': 2}

    def test_dict_merge_all_keys_overridden(self):
        """Merging where all default keys are overridden"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'config', 'cls': 'dict', 'default': {'x': 10, 'y': 20}}
            ]}

        model = TestModel(json={'config': {'x': 100, 'y': 200}})
        assert model.get_config() == {'x': 100, 'y': 200}

    def test_dict_merge_with_none_values(self):
        """Dict merge with None values"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'config', 'cls': 'dict', 'default': {'a': 'default'}}
            ]}

        model = TestModel(json={'config': {'a': None}})
        # Merge should set 'a' to None
        assert model.get_config()['a'] is None


# ============================================================================
# TestOverrideVsMerge - Override vs Merge Interaction
# ============================================================================

class TestOverrideVsMerge:
    """Test interactions between override operator and merge behavior."""

    def test_override_prevents_list_extend(self):
        """Override ! prevents list extension"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'items', 'cls': 'list', 'default': [1, 2]}]}

        # Without override: extends to [1, 2, 3]
        model_extend = TestModel(json={'items': [3]})
        assert model_extend.get_items() == [1, 2, 3]

        # With override: replaces with [3]
        model_override = TestModel(json={'items!': [3]})
        assert model_override.get_items() == [3]

    def test_override_prevents_dict_merge(self):
        """Override ! prevents dict merge"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'config', 'cls': 'dict', 'default': {'a': 1, 'b': 2}}
            ]}

        # Without override: merges to {'a': 1, 'b': 2, 'c': 3}
        model_merge = TestModel(json={'config': {'c': 3}})
        assert model_merge.get_config() == {'a': 1, 'b': 2, 'c': 3}

        # With override: replaces with {'c': 3}
        model_override = TestModel(json={'config!': {'c': 3}})
        assert model_override.get_config() == {'c': 3}

    def test_override_same_behavior_primitives(self):
        """Override ! has same behavior for primitives as normal"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'text', 'cls': 'str', 'default': 'original'}
            ]}

        model_normal = TestModel(json={'text': 'new'})
        model_override = TestModel(json={'text!': 'new'})

        # Both should result in same value for primitives
        assert model_normal.get_text() == 'new'
        assert model_override.get_text() == 'new'
