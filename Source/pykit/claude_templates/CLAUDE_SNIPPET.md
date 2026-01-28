# PyKit Integration

This project uses PyKit for configuration management and utilities.

## PyKit ModelBase System

PyKit provides a metaclass-based JSON configuration system. For detailed guidance on creating and maintaining ModelBase classes, see the bundled skill in `.claude/skills/pykit/modelbase.md`.

### Key Concepts

- **ALLOWED_JSON_KEYS**: Define your configuration schema with type information
- **Automatic Attributes**: JSON keys become typed Python attributes
- **Versioning**: Support multiple schema versions for backward compatibility
- **Include Directives**: Modular configuration with `__include__`, `__include_one__`, `__include_some__`
- **IDE Support**: Generate `.pyi` stub files for autocomplete and type checking

### Quick Reference

```python
import pykit

class MyConfig(pykit.ModelBase, metaclass=pykit.JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'myapp.config',
        1: [
            {'key': 'host', 'cls': 'str', 'default': 'localhost'},
            {'key': 'port', 'cls': 'int', 'default': 8080},
            {'key': 'features', 'cls': 'list', 'valuecls': 'str'},
        ]
    }

# Load from file
config = MyConfig(config='config.json')
print(config.host)  # IDE autocomplete works!
```

### Generate IDE Stubs

To get full IDE autocomplete support for your models:

```bash
python -m pykit.stub_generator --scan Source --output-dir Build/.ide/stubs
```

Add `Build/.ide/stubs` to your IDE's Python path configuration.

## PyKit Documentation

For complete PyKit documentation, visit:
- JSON Model System: See PyKit's `Documents/JSON_MODEL.md`
- IDE Support: See PyKit's `Documents/IDE_SUPPORT.md`
- Full API: See PyKit's `README.md`
