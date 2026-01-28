# IDE Support for PyKit Model Classes

PyKit uses a sophisticated metaclass system to dynamically create typed attributes from JSON configurations. This document explains how to get full IDE support (autocomplete, type checking) for these dynamically-created attributes.

## The Problem

When you define a PyKit model class with `ALLOWED_JSON_KEYS`, the metaclass creates attributes, getters, and setters at runtime:

```python
class Tool(pykit.ModelBase, metaclass=pykit.JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'pykit:tooling',
        1: [
            {'key': 'toolid',  'cls': 'str',  'default': None},
            {'key': 'silent',  'cls': 'bool', 'default': False},
        ],
    }

# These are created dynamically:
tool.toolid          # IDE can't see this
tool.get_toolid()    # IDE can't autocomplete this
tool.set_toolid()    # IDE can't see this
```

IDEs like VSCode and PyCharm can't autocomplete these attributes because they're created at runtime, not visible in the source code.

## Solutions

### Solution 1: Runtime Attribute Discovery (Built-in)

PyKit now includes `__getattr__` and `__dir__` methods that help IDEs discover attributes at runtime.

**What this gives you:**
- IDEs can see what attributes are available via `dir()` inspection
- Better error messages when you access non-existent attributes
- Runtime support for dynamic attribute access

**How to use it:**
Just use your model as normal. IDEs that support dynamic attribute discovery (most modern ones) will now show available attributes.

```python
tool = Tool(config='config.json')

# IDEs can now suggest these via __dir__:
tool.toolid
tool.get_toolid()
tool.set_toolid()
```

### Solution 2: Generate .pyi Stub Files (Recommended for Full IDE Support)

For complete IDE support including full autocomplete, type checking, and go-to-definition, generate `.pyi` stub files.

#### Why use stub files?

- **Full IDE Support**: VSCode, PyCharm, and other IDEs will provide complete autocomplete
- **Type Checking**: Tools like `mypy`, `pyright`, and `pylance` can type-check your code
- **Documentation**: Hover tooltips show attribute types and methods
- **Go-to-Definition**: Jump directly to attribute definitions

#### How to generate stub files

The `stub_generator.py` tool can generate `.pyi` files automatically:

```bash
# Generate stub for a single model file
python3 -m pykit.stub_generator --file Source/pykit/models.py --model MyModel

# Generate stub for a single model and specify output
python3 -m pykit.stub_generator --file Source/pykit/models.py --model MyModel --output Source/pykit/models.pyi

# Scan entire directory and generate stubs for all models
python3 -m pykit.stub_generator --scan Source/pykit
```

#### Stub file example

When you generate a stub for this class:

```python
class Tool(pykit.ModelBase, metaclass=pykit.JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'pykit:tooling',
        1: [
            {'key': 'toolid', 'cls': 'str', 'default': None},
            {'key': 'silent', 'cls': 'bool', 'default': False},
        ],
    }
```

The generated `models.pyi` file will contain:

```python
# Stub file for Tool
# This file is auto-generated to provide IDE support for dynamically-created attributes

from typing import Any

class Tool:
    def __init__(self, config: str | None = None, json: str | dict | None = None) -> None: ...

    toolid: str
    def get_toolid(self) -> str | None: ...
    def set_toolid(self, value: str) -> None: ...

    silent: bool
    def get_silent(self) -> bool | None: ...
    def set_silent(self, value: bool) -> None: ...

    def __dir__(self) -> list[str]: ...
    def __repr__(self) -> str: ...
    def reset_include_processed(self) -> None: ...
```

Now your IDE knows exactly what attributes and methods are available!

#### Integration with build system

To automate stub generation as part of your build:

**Option 1: Add to Bif build system (experimental)**

You can integrate stub generation into your Bif build configuration in `bif.js5` or as a build phase in `Config/imap.yml`.

**Option 2: Pre-commit hook**

Create a script `.git/hooks/pre-commit` to regenerate stubs before committing:

```bash
#!/bin/bash
python3 -m pykit.stub_generator --scan Source/pykit
git add Source/pykit/*.pyi
```

**Option 3: Manual regeneration**

Run the stub generator after changing `ALLOWED_JSON_KEYS` definitions:

```bash
python3 -m pykit.stub_generator --scan Source/pykit
```

## IDE Configuration

### VSCode

For best results with VSCode, install the Pylance extension:
1. Install "Pylance" extension
2. Update your `.vscode/settings.json`:

```json
{
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "[python]": {
        "editor.defaultFormatter": "ms-python.python",
        "editor.formatOnSave": true
    },
    "python.analysis.typeCheckingMode": "strict"
}
```

### PyCharm

PyCharm automatically supports `.pyi` stub files. Just generate them and they'll be picked up automatically.

### Type Checking with mypy/pyright

Add a `pyproject.toml` or `mypy.ini`:

```ini
[mypy]
python_version = 3.10
strict = True
```

Then run:

```bash
mypy Source/pykit
pyright Source/pykit
```

## Best Practices

1. **Regenerate stubs when you update ALLOWED_JSON_KEYS**: The stub generator should be run whenever you modify model definitions
2. **Check stub files into version control**: Version control `.pyi` files so they're available to all team members
3. **Use type annotations in custom methods**: When adding methods to model classes, use type annotations:

```python
class Tool(pykit.ModelBase, metaclass=pykit.JSONMeta):
    ALLOWED_JSON_KEYS = {...}

    def is_silent(self) -> bool:
        """Check if tool is silent."""
        return self.get_silent() == True
```

4. **Keep stubs up-to-date**: Regenerate stubs during development to catch type issues early

## Troubleshooting

### IDE doesn't show autocomplete

1. **Check that `.pyi` file exists** next to your `.py` file
2. **Restart your IDE** to reload type information
3. **Verify stub file format** by opening it and checking it's valid Python
4. **Run stub generator again** in case definitions changed

### Type checker reports errors

1. **Regenerate stubs** if you updated `ALLOWED_JSON_KEYS`
2. **Check Python version** - ensure your `pyproject.toml` or `mypy.ini` matches your target version
3. **Verify module imports** - make sure all custom classes in `cls` fields are importable

### Stub generator can't find my model

1. **Ensure class inherits from `ModelBase`** and uses `JSONMeta` metaclass
2. **Ensure class has `ALLOWED_JSON_KEYS`** defined
3. **Check file path** - generator needs exact path to your Python files
4. **Verify syntax** - the Python file must parse correctly

## Limitations

- **Stubs are generated from static analysis**: Complex `ALLOWED_JSON_KEYS` definitions using variables or function calls might not be parsed correctly
- **Dynamic class references**: If you reference classes by string that are resolved at runtime, the stub generator can't resolve them
- **Version handling**: Stub generator uses the latest version from `ALLOWED_JSON_KEYS` - older versions aren't included in stubs

## References

- [PEP 484 - Type Hints](https://www.python.org/dev/peps/pep-0484/)
- [Python Stub Files](https://peps.python.org/pep-0484/#stub-files)
- [MyPy Documentation](https://mypy.readthedocs.io/)
- [Pylance Documentation](https://github.com/microsoft/pylance-release)
