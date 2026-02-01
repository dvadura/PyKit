# PyKit

Python utility library providing a JSON based model system, thread safe logging and other thread utilities, 
and a small set of useful file operations for Python applications.

## Features

- **JSON Model System** - Metaclass-based JSON-to-Python class conversion with typed attributes
  - Schema versioning with automatic backward compatibility
  - Runtime filtering via `dsl_version` - old apps automatically ignore new config keys
  - Include directives for modular configuration
  - JSON5 support with comments and trailing commas
- **Advanced Logging** - Thread-aware logging with log level control and custom log levels
- **File Operations** - Utilities for file hashing, copying, zipping, and directory management
- **Stub Generation** - Generate `.pyi` files for IDE autocomplete and type checking support
- **Thread Utilities** - Thread-safe data structures and thread ID tracking

## Installation

### From local package file:

```bash
pip install Artifacts/uni/any/pykit-1.0-2026108_2225-py3-none-any.lib.whl
# or
tar xzf pykit-1.0-2026108_2225-py3-src.tar.gz -> pykit-1.0/...
```

### From source directory:

```bash
cd /path/to/pykit-1.0
pip install .
```

### Editable/development mode:

```bash
pip install -e /path/to/pykit-1.0
```

### GitHub checkout:
```
main branch => latest commits
tag pykit-1.0-2026108_2225-py3 => that specific release
```
Note releases are typically tagged. Branches occur only for reased revisions
needing a hot fix.

## Quick Start
If you are curious why the PyKit Model framework is useful, then visit: [Why You Need PyKit](Documents/WHY_YOU_WANT_PYKIT.md).
Otherwise, here is a quick reference for how to use it.

### JSON Model System
The entire point of the model system is to not have to write JSON parsing code in order to
create configuration classes from JSON files with automatic type conversion and attribute validation:

```python
import pykit

class Config(pykit.ModelBase, metaclass=pykit.JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'myapp',
        1: [
            {'key': 'host', 'cls': 'str', 'default': 'localhost'},
            {'key': 'port', 'cls': 'int', 'default': 8080},
            {'key': 'debug', 'cls': 'bool', 'default': False},
        ]
    }

# Load from JSON file
config = Config(config='config.json')
print(config.get_host())      # localhost
print(config.host)            # IDE autocomplete works! After running pykit.stub_generator

# Or use a JSON string
import json
config = Config(json=json.dumps({'host': '192.168.1.1', 'port': 5432}))
```

**Key Feature - Backward Compatible Versioning:**
Add new configuration keys in higher versions. Old applications automatically ignore them using the `dsl_version` parameter:
```python
class Config(pykit.ModelBase, metaclass=pykit.JSONMeta):
    ALLOWED_JSON_KEYS = {
        1: [{'key': 'host', 'cls': 'str'}],
        2: [{'key': 'timeout', 'cls': 'int', 'default': 30}],  # New in v2
    }

# V1 app reads v2 config - automatically ignores 'timeout'
config = Config(config='config.json', dsl_version=1)  # No errors!
```

For full details of the JSON model system, check here: [JSON Model System](Documents/JSON_MODEL.md).

### Logging

Pykit implements Thread-aware logging with multiple levels:

```python
import pykit

# Initialize at application startup
pykit.setRootLogger('MyApp')

# Get logger
LOG = pykit.getLogger('mymodule')

# Log at different levels
LOG.v("Vomit message")       # Most detailed
LOG.d("Debug message")
LOG.i("Info message")           # Default level
LOG.w("Warning message")
LOG.e("Error message")          # Most urgent

# Change log level
pykit.mapDefaultLogLevel('DEBUG')
```

### Claude Code Integration

Initialize Claude Code support for your PyKit-based project:

```python
import pykit

# Simple setup - install PyKit skills for Claude Code
pykit.claude_init()

# Full setup - includes skills, settings template, and documentation snippet
pykit.claude_init(include_settings=True, include_snippet=True)
```

This installs:
- `.claude/skills/pykit/modelbase.md` - Claude skill teaching ModelBase system
- `.claude/settings.local.json` - Template settings (optional)
- `.claude/CLAUDE_SNIPPET.md` - PyKit documentation snippet for your CLAUDE.md (optional)

### Generate IDE Stubs

Generate `.pyi` stub files for IDE autocomplete and type checking:

```bash
# Generate stubs for your project's models
python -m pykit.stub_generator --scan Source --output-dir Build/.ide/stubs

# This creates .pyi files preserving your directory structure
# Example: Source/myapp/models.py → Build/.ide/stubs/myapp/models.pyi
```
For full IDE integration details refer to: [IDE Support Guide](Documents/IDE_SUPPORT.md)

### File Operations

PyKit also includes some utilities for common file operations:

```python
import pykit

# File hashing
hasher = pykit.FastFileHash('SHA256')
file_hash = hasher.hash_file('large_file.bin')

# File copying with a dictionary of terms that should replaced with given values in the output
pykit.copyFileWithReplace('source.txt', 'dest.txt', {})
```

## Complete Documentation

### Getting Started
- [Why You Want PyKit](Documents/WHY_YOU_WANT_PYKIT.md) - See the difference: manual config parsing vs PyKit
- [JSON Model System](Documents/JSON_MODEL.md) - Complete guide to ALLOWED_JSON_KEYS, versioning, includes, and merge behavior
- [IDE Support Guide](Documents/IDE_SUPPORT.md) - Full guide for IDE setup and autocomplete

### Development & Testing
- [Build Guide](Documents/BUILD.md) - Building PyKit from source
- [Test Quick Start](Documents/TEST_QUICK_START.md) - Getting started with testing
- [Test Suite](Documents/TEST_SUMMARY.md) - Test coverage and running tests
- [Changelog](Documents/CHANGELOG.md) - Version history and changes

### Integration & Advanced Usage
- [Claude Code Skill](Source/pykit/skills/modelbase.md) - ModelBase skill for Claude Code IDE integration
- [Bif Dependency Usage](Documents/USING_PYKIT_AS_BIF_DEPENDENCY.md) - **EXPERIMENTAL**: Using PyKit in Bif projects (not officially supported)

**Note**: Bif build system integration is experimental and not officially supported at this time. The standard installation method is via pip as shown above.

## API Reference

### ModelBase System
- `ModelBase` - Base class for JSON-configurable models
- `JSONMeta` - Metaclass for model class definition
- `ModelList` - List wrapper with consistent debug output
- `ModelDict` - Dictionary wrapper with consistent debug output

### Logging
- `setRootLogger(name)` - Initialize root logger at application startup
- `getLogger(name)` - Get named logger instance
- `mapDefaultLogLevel(level)` - Set default log level
- `isDebug()` - Check if debug mode is enabled

### File Operations
- `copyFileWithReplace(src, dest, terms)` - Copy file, replacing destination
- `copyFileTree(src, dest)` - Recursively copy directory tree
- `unzipFile(zipfile, dest)` - Extract zip file
- `moveFiles(src_dir, dest_dir)` - Move files between directories
- `FastFileHash` - Efficient file hashing (SHA256, etc.)

### Utilities
- `isEmpty(value)` - Check if value is empty/None
- `isNotEmpty(value)` - Check if value is not empty
- `toBool(value)` - Convert string to boolean
- `getClass(module, classname)` - Dynamically load class
- `getInstance(clazz, value)` - Create class instance

### Claude Code Integration
- `claude_init(project_dir, force, include_settings, include_snippet)` - Initialize Claude Code support
- `claude_skill()` - Get ModelBase skill content as string
- `install_claude_skills(project_dir, force)` - Install skills to .claude/skills/pykit/
- `stub_generator` - Module for generating .pyi stub files

## Requirements

- Python 3.10 or later
- pyjson5 >= 1.6.0
- typing-extensions >= 4.0.0

## License

Apache License 2.0 - See [LICENSE-APACHE-2.0.txt](LICENSE-APACHE-2.0.txt)

## Author

Dennis Vadura <dennis.vadura@gmail.com>

## Contributing

Contributions are welcome! Please ensure:
- Code follows existing patterns and style
- Changes are tested
- Documentation is updated
- Commit messages are clear and descriptive

## Support

For issues, questions, or contributions, please refer to the project documentation or create an issue on the project repository.
