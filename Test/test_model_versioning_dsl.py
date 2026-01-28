"""
Tests for model.py schema versioning DSL runtime filtering system.

This test suite focuses on the NEW runtime filtering capabilities introduced
by the dsl_version parameter and the associated schema version tracking system.

Covers:
- Schema version tracking attributes (_{key}__schema_version)
- Lambda setter tracking (__set_{key}_lambda)
- User override protection (user-defined attributes not overridden by schema)
- DSL version runtime filtering (dsl_version parameter)
- Parse-time filtering in __parse_dom__()
- Type change risks between versions

Relationship to test_model_versioning.py:
- test_model_versioning.py validates the schema DEFINITION system (pinned, overrides)
- THIS file validates the runtime FILTERING system (dsl_version parameter)
- Both test the same underlying implementation but different aspects
"""

import pytest
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import ModelBase, JSONMeta


# ============================================================================
# TestSchemaVersionTracking - Internal Version Metadata
# ============================================================================

class TestSchemaVersionTracking:
    """Test that schema version metadata is correctly tracked."""

    def test_schema_version_attribute_created(self):
        """Verify _{key}__schema_version attribute exists for each schema key"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'name', 'cls': 'str'}]
            }

        # Should have schema version tracking attribute
        assert hasattr(TestModel, '_name__schema_version')

    def test_schema_version_values_correct(self):
        """Verify version numbers are correct for each key"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'v1key', 'cls': 'str'}],
                2: [{'key': 'v2key', 'cls': 'int'}],
                3: [{'key': 'v3key', 'cls': 'bool'}]
            }

        # Check that version tracking has correct values
        assert TestModel._v1key__schema_version == 1
        assert TestModel._v2key__schema_version == 2
        assert TestModel._v3key__schema_version == 3

    def test_lambda_setter_tracking(self):
        """Verify __set_{key}_lambda is set for auto-generated setters"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'auto_key', 'cls': 'str'}]
            }

        # Should have lambda tracking for auto-generated setter
        # Note: The attribute name is NOT mangled because it's set by metaclass
        assert hasattr(TestModel, '__set_auto_key_lambda')
        assert getattr(TestModel, '__set_auto_key_lambda') is True


# ============================================================================
# TestUserOverrideProtection - User-Defined Attributes
# ============================================================================

class TestUserOverrideProtection:
    """Test that user-defined attributes are not overridden by schema."""

    def test_user_defined_attribute_not_overridden(self):
        """Schema doesn't override user-defined attributes"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            # User defines their own attribute BEFORE schema
            _name = "USER_DEFINED"

            ALLOWED_JSON_KEYS = {
                1: [{'key': 'name', 'cls': 'str', 'default': 'SCHEMA_DEFAULT'}]
            }

        # User's value should be preserved
        assert TestModel._name == "USER_DEFINED"
        # But schema version should NOT exist (protection mechanism)
        assert not hasattr(TestModel, '_name__schema_version')

    def test_user_defined_getter_not_overridden(self):
        """Schema doesn't override user-defined getters"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            _value = None

            def get_value(self):
                """Custom getter"""
                return "CUSTOM_GETTER"

            ALLOWED_JSON_KEYS = {
                1: [{'key': 'value', 'cls': 'str'}]
            }

        model = TestModel()
        # User's getter should be used
        assert model.get_value() == "CUSTOM_GETTER"

    def test_user_defined_setter_not_overridden(self):
        """Schema doesn't override user-defined setters"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            _counter = 0

            def set_counter(self, value):
                """Custom setter that doubles the value"""
                self._counter = value * 2

            ALLOWED_JSON_KEYS = {
                1: [{'key': 'counter', 'cls': 'int'}]
            }

        model = TestModel()
        model.set_counter(10)
        # User's setter logic should apply
        assert model._counter == 20
        # Lambda tracking should NOT exist for user-defined setter
        assert not hasattr(TestModel, '__set_counter_lambda')

    def test_user_property_complete_override(self):
        """User can override both attribute and methods completely"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            _config = "USER_CONFIG"

            def get_config(self):
                return f"WRAPPED: {self._config}"

            def set_config(self, value):
                self._config = f"SET: {value}"

            ALLOWED_JSON_KEYS = {
                1: [{'key': 'config', 'cls': 'str', 'default': 'SCHEMA_DEFAULT'}]
            }

        model = TestModel()
        # User's methods should work
        assert model.get_config() == "WRAPPED: USER_CONFIG"
        model.set_config("test")
        assert model._config == "SET: test"
        assert model.get_config() == "WRAPPED: SET: test"


# ============================================================================
# TestSchemaVersionOverride - Version Override Logic
# ============================================================================

class TestSchemaVersionOverride:
    """Test schema version override behavior."""

    def test_higher_version_overrides_lower(self):
        """Version 2 key overrides version 1 key"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'port', 'cls': 'int', 'default': 8080}],
                2: [{'key': 'port', 'cls': 'int', 'default': 9000}]
            }

        model = TestModel()
        # Version 2 default should win
        assert model.get_port() == 9000

    def test_schema_override_updates_version_attribute(self):
        """__schema_version updates when override occurs"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'value', 'cls': 'str'}],
                2: [{'key': 'value', 'cls': 'int'}],
                3: [{'key': 'value', 'cls': 'bool'}]
            }

        # Schema version should reflect the LAST version that defined it
        assert TestModel._value__schema_version == 3

    def test_pinned_version_prevents_override(self):
        """Pinned version stops processing at specified version"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                'pinned': 1,
                1: [{'key': 'val', 'cls': 'str', 'default': 'v1'}],
                2: [{'key': 'val', 'cls': 'str', 'default': 'v2'}]
            }

        model = TestModel()
        # Version 1 should win because pinned=1 stops at version 1
        assert model.get_val() == 'v1'
        assert TestModel._val__schema_version == 1

    def test_version_override_type_change(self):
        """Higher version can change attribute type"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'config', 'cls': 'int', 'default': 8080}],
                2: [{'key': 'config', 'cls': 'str', 'default': 'http://localhost'}]
            }

        # Type metadata should reflect version 2
        assert TestModel._config__class == 'str'
        model = TestModel()
        assert isinstance(model.get_config(), str)
        assert model.get_config() == 'http://localhost'


# ============================================================================
# TestDSLVersionRuntimeControl - Runtime Filtering
# ============================================================================

class TestDSLVersionRuntimeControl:
    """Test DSL version runtime filtering system.

    This is the PRIMARY NEW FEATURE being tested - runtime filtering
    of schema attributes based on dsl_version parameter.
    """

    def test_dsl_version_default_max(self):
        """Default dsl_version allows all schema versions"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'v1', 'cls': 'str'}],
                2: [{'key': 'v2', 'cls': 'str'}],
                3: [{'key': 'v3', 'cls': 'str'}]
            }

        # No dsl_version specified - should see all versions
        model = TestModel(json={'v1': 'a', 'v2': 'b', 'v3': 'c'})
        assert model.get_v1() == 'a'
        assert model.get_v2() == 'b'
        assert model.get_v3() == 'c'
        assert model._dsl_version == sys.maxsize

    def test_dsl_version_filters_higher_versions(self):
        """Setting dsl_version=1 ignores version 2+ keys at parse time"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'host', 'cls': 'str', 'default': 'localhost'}],
                2: [{'key': 'timeout', 'cls': 'int', 'default': 30}]
            }

        # Version 1 app - should NOT see timeout (v2 key)
        model_v1 = TestModel(json={'host': 'example.com', 'timeout': 60}, dsl_version=1)
        assert model_v1.get_host() == 'example.com'
        # timeout exists as attribute but should still have default value
        # because parse-time filtering prevented the JSON value from being set
        assert model_v1.get_timeout() == 30  # Default, not 60 from JSON

    def test_dsl_version_includes_equal_version(self):
        """dsl_version=2 includes version 2 keys"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'v1', 'cls': 'str'}],
                2: [{'key': 'v2', 'cls': 'str'}],
                3: [{'key': 'v3', 'cls': 'str'}]
            }

        # Version 2 app - should see v1 and v2, but NOT v3
        model_v2 = TestModel(json={'v1': 'a', 'v2': 'b', 'v3': 'c'}, dsl_version=2)
        assert model_v2.get_v1() == 'a'
        assert model_v2.get_v2() == 'b'
        # v3 exists but has None default (wasn't set from JSON)
        assert model_v2.get_v3() is None

    def test_dsl_version_from_json_parsing(self):
        """Values from JSON respect dsl_version filter"""
        class ConfigModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [
                    {'key': 'name', 'cls': 'str', 'default': 'app'},
                    {'key': 'port', 'cls': 'int', 'default': 8000}
                ],
                2: [
                    {'key': 'ssl_enabled', 'cls': 'bool', 'default': False}
                ],
                3: [
                    {'key': 'workers', 'cls': 'int', 'default': 1}
                ]
            }

        json_data = {
            'name': 'myapp',
            'port': 9000,
            'ssl_enabled': True,
            'workers': 4
        }

        # V1 app sees only v1 keys from JSON
        v1_config = ConfigModel(json=json_data, dsl_version=1)
        assert v1_config.get_name() == 'myapp'
        assert v1_config.get_port() == 9000
        assert v1_config.get_ssl_enabled() is False  # Default (JSON value ignored)
        assert v1_config.get_workers() == 1  # Default (JSON value ignored)

        # V2 app sees v1 and v2 keys from JSON
        v2_config = ConfigModel(json=json_data, dsl_version=2)
        assert v2_config.get_name() == 'myapp'
        assert v2_config.get_port() == 9000
        assert v2_config.get_ssl_enabled() is True  # From JSON
        assert v2_config.get_workers() == 1  # Default (v3 key ignored)

        # V3 app sees all keys from JSON
        v3_config = ConfigModel(json=json_data, dsl_version=3)
        assert v3_config.get_name() == 'myapp'
        assert v3_config.get_port() == 9000
        assert v3_config.get_ssl_enabled() is True
        assert v3_config.get_workers() == 4  # From JSON

    def test_dsl_version_with_version_overrides(self):
        """DSL version filtering works correctly when schema has overrides"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'url', 'cls': 'str', 'default': 'v1_url'}],
                2: [{'key': 'url', 'cls': 'str', 'default': 'v2_url'}],  # Override
                3: [{'key': 'extra', 'cls': 'str', 'default': 'v3_extra'}]
            }

        # The schema defines 'url' in both v1 and v2 (override)
        # Schema version for 'url' should be 2 (the override)
        assert TestModel._url__schema_version == 2

        # V1 app should see 'url' (it's in v1 even though overridden in v2)
        # But the DEFAULT comes from v2 (schema level)
        v1_model = TestModel(json={'url': 'custom_v1', 'extra': 'ignored'}, dsl_version=1)
        # url is in v1, so it CAN be set, but schema version is 2 > dsl_version 1
        # So at parse time, the JSON value should be IGNORED
        assert v1_model.get_url() == 'v2_url'  # Schema default (v2 won the override)
        assert v1_model.get_extra() == 'v3_extra'  # Default (v3 ignored by dsl_version=1)

        # V2 app should see both 'url' and have its JSON value set
        v2_model = TestModel(json={'url': 'custom_v2', 'extra': 'ignored'}, dsl_version=2)
        assert v2_model.get_url() == 'custom_v2'  # JSON value (version 2 <= dsl_version 2)
        assert v2_model.get_extra() == 'v3_extra'  # Default (v3 ignored)


# ============================================================================
# TestTypeChangeRisks - Edge Cases and Documented Risks
# ============================================================================

class TestTypeChangeRisks:
    """Document behavior when types change between schema versions.

    These tests document ACCEPTABLE RISKS when schema evolution includes
    type changes. This is expected behavior, not a bug.
    """

    def test_version_type_change_risk_int_to_str(self):
        """Document behavior when int becomes str across versions.

        ACCEPTABLE RISK: If a v1 app parses a v2 schema, type mismatches
        can occur. This is expected - apps should use appropriate dsl_version.
        """
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'port', 'cls': 'int', 'default': 8080}],
                2: [{'key': 'port', 'cls': 'str', 'default': 'http://localhost'}]
            }

        # Schema uses version 2 definition (str)
        assert TestModel._port__class == 'str'

        # V1 app with v1 data (int) - but schema expects str now
        # This is the RISK - schema evolved but v1 app might expect int
        v1_model = TestModel(json={'port': 9000}, dsl_version=1)
        # The value won't be set because schema version (2) > dsl_version (1)
        # So we get the default, which is a str
        assert v1_model.get_port() == 'http://localhost'
        assert isinstance(v1_model.get_port(), str)

    def test_version_type_change_risk_list_to_dict(self):
        """Document behavior when list becomes dict across versions.

        ACCEPTABLE RISK: Collection type changes require careful migration.
        """
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'tags', 'cls': 'list', 'valuecls': 'str', 'default': []}],
                2: [{'key': 'tags', 'cls': 'dict', 'default': {}}]
            }

        # Schema uses version 2 definition (dict)
        assert TestModel._tags__class == 'dict'

        # V1 app expecting list gets dict default
        v1_model = TestModel(json={'tags': ['a', 'b']}, dsl_version=1)
        # JSON value ignored (v2 schema > v1 dsl_version), gets v2 default
        assert v1_model.get_tags() == {}
        assert isinstance(v1_model.get_tags(), dict)

    def test_version_override_with_default_change(self):
        """Default value changes between versions work as expected"""
        class TestModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [{'key': 'retries', 'cls': 'int', 'default': 3}],
                2: [{'key': 'retries', 'cls': 'int', 'default': 5}],
                3: [{'key': 'retries', 'cls': 'int', 'default': 10}]
            }

        # Schema default is from v3 (last override)
        v1_model = TestModel(dsl_version=1)
        v2_model = TestModel(dsl_version=2)
        v3_model = TestModel(dsl_version=3)

        # All get the same default (from v3, the final override)
        # This is because defaults are set at SCHEMA time, not PARSE time
        assert v1_model.get_retries() == 10
        assert v2_model.get_retries() == 10
        assert v3_model.get_retries() == 10


# ============================================================================
# TestIntegrationScenarios - Full Workflow Tests
# ============================================================================

class TestIntegrationScenarios:
    """Integration tests combining multiple versioning features."""

    def test_full_version_evolution_scenario(self):
        """Complete scenario: v1 → v2 → v3 with overrides and filtering"""
        class APIConfig(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [
                    {'key': 'endpoint', 'cls': 'str', 'default': '/api/v1'},
                    {'key': 'timeout', 'cls': 'int', 'default': 30}
                ],
                2: [
                    {'key': 'endpoint', 'cls': 'str', 'default': '/api/v2'},  # Override
                    {'key': 'auth_enabled', 'cls': 'bool', 'default': False}
                ],
                3: [
                    {'key': 'rate_limit', 'cls': 'int', 'default': 100}
                ]
            }

        json_v1 = {'endpoint': '/custom', 'timeout': 60}
        json_v2 = {'endpoint': '/custom', 'timeout': 60, 'auth_enabled': True}
        json_v3 = {'endpoint': '/custom', 'timeout': 60, 'auth_enabled': True, 'rate_limit': 500}

        # V1 app with v1 data
        v1_app = APIConfig(json=json_v1, dsl_version=1)
        assert v1_app.get_endpoint() == '/api/v2'  # Default (schema v2 > dsl v1)
        assert v1_app.get_timeout() == 60  # From JSON (v1)
        assert v1_app.get_auth_enabled() is False  # Default (v2 ignored)
        assert v1_app.get_rate_limit() == 100  # Default (v3 ignored)

        # V2 app with v2 data
        v2_app = APIConfig(json=json_v2, dsl_version=2)
        assert v2_app.get_endpoint() == '/custom'  # From JSON (v2)
        assert v2_app.get_timeout() == 60  # From JSON (v1)
        assert v2_app.get_auth_enabled() is True  # From JSON (v2)
        assert v2_app.get_rate_limit() == 100  # Default (v3 ignored)

        # V3 app with v3 data
        v3_app = APIConfig(json=json_v3, dsl_version=3)
        assert v3_app.get_endpoint() == '/custom'
        assert v3_app.get_timeout() == 60
        assert v3_app.get_auth_enabled() is True
        assert v3_app.get_rate_limit() == 500  # From JSON (v3)

    def test_mixed_version_keys_with_dsl_filter(self):
        """Multiple versions with selective dsl_version filtering"""
        class MixedModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {
                1: [
                    {'key': 'alpha', 'cls': 'str'},
                    {'key': 'beta', 'cls': 'str'}
                ],
                2: [
                    {'key': 'gamma', 'cls': 'str'},
                    {'key': 'delta', 'cls': 'str'}
                ],
                3: [
                    {'key': 'epsilon', 'cls': 'str'}
                ]
            }

        json_data = {
            'alpha': 'a',
            'beta': 'b',
            'gamma': 'g',
            'delta': 'd',
            'epsilon': 'e'
        }

        # DSL v1: sees alpha, beta
        model_v1 = MixedModel(json=json_data, dsl_version=1)
        assert model_v1.get_alpha() == 'a'
        assert model_v1.get_beta() == 'b'
        assert model_v1.get_gamma() is None
        assert model_v1.get_delta() is None
        assert model_v1.get_epsilon() is None

        # DSL v2: sees alpha, beta, gamma, delta
        model_v2 = MixedModel(json=json_data, dsl_version=2)
        assert model_v2.get_alpha() == 'a'
        assert model_v2.get_beta() == 'b'
        assert model_v2.get_gamma() == 'g'
        assert model_v2.get_delta() == 'd'
        assert model_v2.get_epsilon() is None

    def test_versioning_with_user_overrides(self):
        """User-defined attributes interact correctly with versioning

        IMPORTANT: User override protection only prevents schema from setting
        the DEFAULT value. JSON parsing can still override the value at runtime.
        This is correct behavior - the protection is at schema definition time,
        not parse time.
        """
        class CustomModel(ModelBase, metaclass=JSONMeta):
            # User defines 'name' before schema
            _name = "HARDCODED"

            def get_name(self):
                return f"CUSTOM: {self._name}"

            ALLOWED_JSON_KEYS = {
                1: [{'key': 'name', 'cls': 'str', 'default': 'default_name'}],
                2: [{'key': 'version', 'cls': 'int', 'default': 2}]
            }

        # User's name default is protected from schema default
        assert CustomModel._name == "HARDCODED"
        assert not hasattr(CustomModel, '_name__schema_version')

        # But 'version' from schema should work
        assert hasattr(CustomModel, '_version__schema_version')
        assert CustomModel._version__schema_version == 2

        # User's getter is used, but JSON can still set the underlying attribute
        # This is EXPECTED - protection is from schema defaults, not JSON parsing
        model = CustomModel(json={'name': 'from_json', 'version': 5}, dsl_version=2)
        assert model.get_name() == "CUSTOM: from_json"
        assert model.get_version() == 5

        # Without JSON, user's hardcoded value is preserved
        model_no_json = CustomModel(dsl_version=2)
        assert model_no_json.get_name() == "CUSTOM: HARDCODED"
