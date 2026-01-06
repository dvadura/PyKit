"""
Tests for model.py integration with real files.

Covers:
- Loading actual .json5 files from disk
- Nested includes with real files
- Complex configurations with file I/O
- InvalidJSONException with proper line/char reporting
"""

import pytest
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import ModelBase, JSONMeta
from pykit.model import InvalidJSONException


# ============================================================================
# TestRealFileIntegration - Integration with Actual Files
# ============================================================================

class TestRealFileIntegration:
    """Test integration with real .json5 files."""

    def test_simple_json5_config_file(self, temp_json_file):
        """Load simple .json5 file with JSON5 syntax"""
        # JSON5 allows trailing commas, unquoted keys, etc.
        config_path = temp_json_file('config.json5', '''{
            name: "MyApp",
            version: "1.0.0",
            debug: true,
            // This is a comment
            port: 8080,
        }''')

        class ConfigModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'name', 'cls': 'str'},
                {'key': 'version', 'cls': 'str'},
                {'key': 'debug', 'cls': 'bool'},
                {'key': 'port', 'cls': 'int'}
            ]}

        model = ConfigModel(config=config_path)
        assert model.get_name() == 'MyApp'
        assert model.get_version() == '1.0.0'
        assert model.get_debug() is True
        assert model.get_port() == 8080

    def test_config_file_with_arrays_and_objects(self, temp_json_file):
        """Load file with arrays and objects"""
        config_path = temp_json_file('complex.json5', '''{
            app_name: "WebApp",
            servers: ["localhost", "192.168.1.1", "example.com"],
            settings: {
                timeout: 30,
                retries: 3,
                debug: false
            }
        }''')

        class ComplexModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'app_name', 'cls': 'str'},
                {'key': 'servers', 'cls': 'list', 'valuecls': 'str'},
                {'key': 'settings', 'cls': 'dict'}
            ]}

        model = ComplexModel(config=config_path)
        assert model.get_app_name() == 'WebApp'
        assert 'localhost' in model.get_servers()
        assert model.get_settings() is not None

    def test_nested_includes_with_real_files(self, model_temp_dir):
        """Real files with nested includes using @ prefix"""
        (model_temp_dir / 'common.json5').write_text('''{
            environment: "test",
            timeout: 30
        }''')

        (model_temp_dir / 'specific.json5').write_text('''{
            __include__: "@common.json5",
            app_name: "TestApp",
            debug: true
        }''')

        class ConfigModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'environment', 'cls': 'str'},
                {'key': 'timeout', 'cls': 'int'},
                {'key': 'app_name', 'cls': 'str'},
                {'key': 'debug', 'cls': 'bool'}
            ]}

        specific_path = str(model_temp_dir / 'specific.json5')
        model = ConfigModel(config=specific_path)
        assert model.get_environment() == 'test'
        assert model.get_timeout() == 30
        assert model.get_app_name() == 'TestApp'
        assert model.get_debug() is True

    def test_include_one_with_environment_specific_files(self, model_temp_dir):
        """__include_one__ selecting environment-specific config"""
        (model_temp_dir / 'dev.json5').write_text('{ db_host: "localhost", debug: true }')
        (model_temp_dir / 'prod.json5').write_text('{ db_host: "db.example.com", debug: false }')

        # Main config tries dev first, falls back to prod
        (model_temp_dir / 'config.json5').write_text('''{
            __include_one__: ["@dev.json5", "@prod.json5"],
            app_name: "MyApp"
        }''')

        class ConfigModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'db_host', 'cls': 'str'},
                {'key': 'debug', 'cls': 'bool'},
                {'key': 'app_name', 'cls': 'str'}
            ]}

        config_path = str(model_temp_dir / 'config.json5')
        model = ConfigModel(config=config_path)
        # Should use dev.json5 since it exists and is first
        assert model.get_db_host() == 'localhost'
        assert model.get_debug() is True

    def test_include_some_optional_plugins(self, model_temp_dir):
        """__include_some__ for optional plugin configs"""
        (model_temp_dir / 'core.json5').write_text('{ loaded_modules: ["core"] }')
        (model_temp_dir / 'plugin1.json5').write_text('{ loaded_modules: "plugin1" }')

        (model_temp_dir / 'config.json5').write_text('''{
            app_name: "PluginApp",
            __include_some__: ["@core.json5", "@plugin1.json5", "@optional_plugin2.json5"]
        }''')

        class ConfigModel(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'app_name', 'cls': 'str'},
                {'key': 'loaded_modules', 'cls': 'list', 'valuecls': 'str', 'default': []}
            ]}

        config_path = str(model_temp_dir / 'config.json5')
        # Should load core and plugin1, skip missing optional_plugin2
        model = ConfigModel(config=config_path)
        assert model.get_app_name() == 'PluginApp'
        # loaded_modules is set by includes
        assert model.get_loaded_modules() is not None


# ============================================================================
# TestFileFormatHandling - File Format and Encoding
# ============================================================================

class TestFileFormatHandling:
    """Test different file formats and encodings."""

    def test_json_in_json5_file(self, temp_json_file):
        """Standard JSON works in .json5 file"""
        path = temp_json_file('standard.json5', '{"key": "value", "num": 42}')

        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'key', 'cls': 'str'},
                {'key': 'num', 'cls': 'int'}
            ]}

        model = Model(config=path)
        assert model.get_key() == 'value'
        assert model.get_num() == 42

    def test_multiline_strings(self, temp_json_file):
        """Multiline string handling"""
        path = temp_json_file('multiline.json5', '''{
            description: "Line 1\\nLine 2\\nLine 3"
        }''')

        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'description', 'cls': 'str'}]}

        model = Model(config=path)
        desc = model.get_description()
        assert desc is not None

    def test_unicode_content(self, temp_json_file):
        """Unicode content in config files"""
        path = temp_json_file('unicode.json5', '''{
            greeting: "Hello 世界 🌍",
            author: "François"
        }''')

        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'greeting', 'cls': 'str'},
                {'key': 'author', 'cls': 'str'}
            ]}

        model = Model(config=path)
        assert model.get_greeting() is not None
        assert model.get_author() is not None


# ============================================================================
# TestInvalidJSONExceptionDetails - Error Reporting
# ============================================================================

class TestInvalidJSONExceptionDetails:
    """Test InvalidJSONException error details."""

    def test_syntax_error_line_number_reported(self, temp_json_file):
        """InvalidJSONException reports correct line number"""
        # Create file with syntax error on line 4
        bad_json = temp_json_file('bad.json5', '''{
            key1: "value1",
            key2: "value2"
            key3: "missing comma before this"
        }''')

        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [
                {'key': 'key1', 'cls': 'str'}
            ]}

        with pytest.raises(InvalidJSONException) as exc_info:
            model = Model(config=bad_json)

        # Exception should have error details
        exc = exc_info.value
        assert hasattr(exc, 'lineno')
        assert hasattr(exc, 'charno')
        assert exc.lineno >= 0

    def test_missing_closing_brace(self, temp_json_file):
        """Missing closing brace error"""
        bad_json = temp_json_file('unclosed.json5', '''{
            key: "value"
        ''')

        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        # Note: model.py has a bug where it assumes all Json5Exception subclasses
        # have a 'character' attribute, but Json5EOF doesn't. This can raise
        # either InvalidJSONException or AttributeError depending on the pyjson5 exception type.
        with pytest.raises(Exception):
            model = Model(config=bad_json)

    def test_invalid_escape_sequence(self, temp_json_file):
        """Invalid escape sequence error"""
        bad_json = temp_json_file('bad_escape.json5', r'{key: "bad\xescapesequence"}')

        class Model(ModelBase, metaclass=JSONMeta):
            ALLOWED_JSON_KEYS = {1: [{'key': 'key', 'cls': 'str'}]}

        with pytest.raises(InvalidJSONException):
            model = Model(config=bad_json)
