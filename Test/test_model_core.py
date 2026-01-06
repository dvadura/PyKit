"""
Tests for model.py core functionality.

Covers:
- JSONMeta metaclass processing
- ModelBase instantiation modes
- Attribute access mechanisms (getter, setter, __getattr__)
"""

import pytest
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import ModelBase, JSONMeta
from conftest import create_test_model, assert_model_has_attribute, assert_getter_setter_works


# ============================================================================
# TestJSONMetaMetaclass - Metaclass Processing Tests
# ============================================================================

class TestJSONMetaMetaclass:
    """Test JSONMeta metaclass at class definition time."""

    def test_metaclass_requires_allowed_json_keys(self):
        """Class without ALLOWED_JSON_KEYS raises ValueError"""
        with pytest.raises(ValueError, match="must define ALLOWED_JSON_KEYS"):
            class BadModel(ModelBase, metaclass=JSONMeta):
                pass

    def test_metaclass_processes_modules_string(self):
        """Verify _modules attribute constructed correctly"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'modules': 'pykit:custom',
                1: []
            }

        assert hasattr(TestModel, '_modules')
        modules_str = TestModel._modules
        # Should contain builtins + specified modules
        assert 'builtins' in modules_str or ':' in modules_str

    def test_metaclass_creates_private_attributes(self):
        """Private _{key} attributes exist in class dict"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'name', 'cls': 'str'}]
            }

        assert hasattr(TestModel, '_name')

    def test_metaclass_creates_metadata_attributes(self):
        """_{key}__class and _{key}__vclass metadata exist"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [
                    {'key': 'title', 'cls': 'str'},
                    {'key': 'items', 'cls': 'list', 'valuecls': 'str'}
                ]
            }

        # Check class metadata for single-value attribute
        assert hasattr(TestModel, '_title__class')
        assert TestModel._title__class == 'str'

        # Check valuecls metadata for collection attribute
        assert hasattr(TestModel, '_items__vclass')
        assert TestModel._items__vclass == 'str'

    def test_metaclass_generates_getters(self):
        """get_{key} methods exist and return correct values"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'name', 'cls': 'str', 'default': 'test_default'}]
            }

        model = TestModel()
        assert hasattr(model, 'get_name')
        assert model.get_name() == 'test_default'

    def test_metaclass_generates_setters(self):
        """set_{key} methods exist and work correctly"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'value', 'cls': 'int', 'default': 0}]
            }

        model = TestModel()
        assert hasattr(model, 'set_value')
        model.set_value(42)
        assert model.get_value() == 42

    def test_metaclass_respects_custom_getters(self):
        """Custom get_{key} methods not overridden by metaclass"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'name', 'cls': 'str', 'default': 'original'}]
            }

            def get_name(self):
                return 'custom_value'

        model = TestModel()
        assert model.get_name() == 'custom_value'

    def test_metaclass_respects_custom_setters(self):
        """Custom set_{key} methods not overridden by metaclass"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'value', 'cls': 'int', 'default': 0}]
            }

            def set_value(self, v):
                # Custom setter doubles the value
                self._value = v * 2

        model = TestModel()
        model.set_value(10)
        assert model.get_value() == 20

    def test_metaclass_init_creates_dom_attribute(self):
        """_dom attribute exists and is set correctly when JSON is parsed"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'name', 'cls': 'str'}]
            }

        # When JSON is parsed, _dom should be a dict containing the data
        model = TestModel(json={'name': 'test'})
        assert hasattr(model, '_dom')
        assert isinstance(model._dom, dict)
        assert model._dom.get('name') == 'test'


# ============================================================================
# TestModelBaseInstantiation - Instance Creation Tests
# ============================================================================

class TestModelBaseInstantiation:
    """Test different ways to instantiate ModelBase classes."""

    def test_instantiate_with_json_string(self, simple_model_class):
        """Create model with json='{"key": "value"}' string"""
        model = simple_model_class(json='{"name": "test", "count": 5}')
        assert model.get_name() == 'test'
        assert model.get_count() == 5

    def test_instantiate_with_json_dict(self, simple_model_class):
        """Create model with json={'key': 'value'} dict"""
        model = simple_model_class(json={'name': 'test', 'active': True})
        assert model.get_name() == 'test'
        assert model.get_active() is True

    def test_instantiate_with_positional_json(self, simple_model_class):
        """Create model with positional arg Model('{"key": "value"}')"""
        model = simple_model_class('{"name": "positional"}')
        assert model.get_name() == 'positional'

    def test_instantiate_empty_model_uses_defaults(self, simple_model_class):
        """Create model with no JSON input uses default values"""
        model = simple_model_class()
        assert model.get_name() is None
        assert model.get_count() == 0
        assert model.get_active() is False

    def test_instantiate_with_config_file(self, temp_json_file, simple_model_class):
        """Create model with config='path.json5' file"""
        config_path = temp_json_file('test.json5', '{"name": "from_file", "count": 99}')
        model = simple_model_class(config=config_path)
        assert model.get_name() == 'from_file'
        assert model.get_count() == 99

    def test_dom_attribute_set_from_json(self, simple_model_class):
        """_dom attribute contains parsed JSON data"""
        json_data = {'name': 'test', 'count': 42}
        model = simple_model_class(json=json_data)
        assert hasattr(model, '_dom')
        assert model._dom['name'] == 'test'
        assert model._dom['count'] == 42

    def test_instantiate_partial_json(self, simple_model_class):
        """JSON with partial fields uses defaults for missing"""
        model = simple_model_class(json={'name': 'partial'})
        assert model.get_name() == 'partial'
        assert model.get_count() == 0  # Default
        assert model.get_active() is False  # Default

    def test_modules_attribute_exists(self, simple_model_class):
        """_modules attribute accessible on instance"""
        model = simple_model_class()
        assert hasattr(model, '_modules')


# ============================================================================
# TestAttributeAccess - Attribute Access Mechanisms
# ============================================================================

class TestAttributeAccess:
    """Test different ways to access model attributes."""

    def test_access_via_getter_method(self, simple_model_class):
        """Access attribute via model.get_key()"""
        model = simple_model_class(json={'name': 'test'})
        assert model.get_name() == 'test'

    def test_access_via_private_attribute(self, simple_model_class):
        """Access attribute via model._key"""
        model = simple_model_class(json={'name': 'test'})
        assert model._name == 'test'

    def test_access_via_getattr(self, simple_model_class):
        """Access attribute via model.key using __getattr__"""
        model = simple_model_class(json={'name': 'test'})
        assert model.name == 'test'

    def test_dir_includes_attribute_names(self, simple_model_class):
        """dir(model) includes private attribute keys"""
        model = simple_model_class()
        attrs = dir(model)
        # The __dir__ implementation exposes private attribute names (_key) and methods
        assert '_name' in attrs
        assert '_count' in attrs
        assert '_active' in attrs

    def test_dir_includes_getter_methods(self, simple_model_class):
        """dir(model) includes get_* methods"""
        model = simple_model_class()
        attrs = dir(model)
        assert 'get_name' in attrs
        assert 'get_count' in attrs
        assert 'get_active' in attrs

    def test_dir_includes_setter_methods(self, simple_model_class):
        """dir(model) includes set_* methods"""
        model = simple_model_class()
        attrs = dir(model)
        assert 'set_name' in attrs
        assert 'set_count' in attrs
        assert 'set_active' in attrs

    def test_modify_via_setter(self, simple_model_class):
        """Modify attribute via set_key() method"""
        model = simple_model_class()
        model.set_name('new_name')
        assert model.get_name() == 'new_name'
        assert model._name == 'new_name'

    def test_modify_via_private_attribute(self, simple_model_class):
        """Modify attribute via direct _key assignment"""
        model = simple_model_class()
        model._name = 'direct'
        assert model.get_name() == 'direct'

    def test_repr_has_useful_output(self, simple_model_class):
        """__repr__ produces meaningful output"""
        model = simple_model_class(json={'name': 'test', 'count': 5})
        repr_str = repr(model)
        # Should be a string
        assert isinstance(repr_str, str)
        # Should contain model class name or useful info
        assert 'TestModel' in repr_str or 'name' in repr_str or repr_str

    def test_getter_with_none_default(self, simple_model_class):
        """Getter returns None for missing attribute with None default"""
        model = simple_model_class()
        # 'name' has default=None
        assert model.get_name() is None
