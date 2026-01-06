# PyKit

Python utility library providing foundational capabilities for robust Python applications.

## Features

- **JSON Model System** - Metaclass-based JSON-to-Python class conversion with typed attributes
- **Advanced Logging** - Thread-aware logging with log level control and custom log levels
- **File Operations** - Utilities for file hashing, copying, zipping, and directory management
- **Stub Generation** - Generate `.pyi` files for IDE autocomplete and type checking support
- **Thread Utilities** - Thread-safe data structures and thread ID tracking

## Installation

### From local package file:

```bash
pip install pykit-1.0.0-py3-none-any.whl
# or
pip install pykit-1.0.0.tar.gz
```

### From source directory:

```bash
cd /path/to/PyKit
pip install .
```

### Editable/development mode:

```bash
pip install -e /path/to/PyKit
```

## Quick Start
If you are wonder why the PyKit Model framework is useful, then visit: [Why You Need PyKit](Documents/WHY_YOU_NEED_PYKIT.md).

### JSON Model System

Create configuration classes from JSON files with automatic type conversion:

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
print(config.host)            # IDE autocomplete works!

# Or from JSON string
import json
config = Config(json=json.dumps({'host': '192.168.1.1', 'port': 5432}))
```
For full detail on the JSON model system, check here: [JSON Model System](Documents/JSON_MODEL.md).

### Logging

Thread-aware logging with multiple levels:

```python
import pykit

# Initialize at application startup
pykit.setRootLogger('MyApp')

# Get logger
LOG = pykit.getLogger('mymodule')

# Log at different levels
LOG.v("Verbose message")       # Most detailed
LOG.d("Debug message")
LOG.i("Info message")           # Default level
LOG.w("Warning message")
LOG.e("Error message")          # Most urgent

# Change log level
pykit.mapDefaultLogLevel('DEBUG')
```

### Generate IDE Stubs

Generate `.pyi` stub files for IDE autocomplete and type checking:

```bash
# Generate stubs for your project's models
python -m pykit.stub_generator --scan Source --output-dir Build/.ide/stubs

# This creates .pyi files preserving your directory structure
# Example: Source/myapp/models.py → Build/.ide/stubs/myapp/models.pyi
```

### File Operations

Utilities for common file operations:

```python
import pykit

# File hashing
hasher = pykit.FastFileHash('SHA256')
file_hash = hasher.hash_file('large_file.bin')

# File copying with safety
pykit.copyFileWithReplace('source.txt', 'dest.txt')

# Directory operations
pykit.changeDir('path/to/directory')
if not pykit.isEmptyDir('.'):
    pykit.copyFileTree('src_dir', 'dest_dir')
```

## Configuration Examples

### Standard Configuration

```json
{
  "database": {
    "host": "localhost",
    "port": 5432,
    "name": "myapp"
  },
  "logging": {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  }
}
```

### Multi-level JSON with Default Values

```python
class DatabaseConfig(pykit.ModelBase, metaclass=pykit.JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'myapp.config',
        1: [
            {'key': 'host', 'cls': 'str', 'default': 'localhost'},
            {'key': 'port', 'cls': 'int', 'default': 5432},
            {'key': 'timeout', 'cls': 'int', 'default': 30},
        ]
    }

# Unspecified keys use defaults
config = DatabaseConfig(json='{"host": "db.example.com"}')
assert config.get_port() == 5432  # Default value used
```

## Documentation

- [Why You Need PyKit](Documents/WHY_YOU_NEED_PYKIT.md) - See the difference: manual config parsing vs PyKit
- [JSON Model System](Documents/JSON_MODEL.md) - Complete guide to ALLOWED_JSON_KEYS, versioning, includes, and merge behavior
- [IDE Support Guide](Documents/IDE_SUPPORT.md) - Full guide for IDE setup and autocomplete
- [Dependency Usage](Documents/USING_PYKIT_AS_BIF_DEPENDENCY.md) - Using PyKit in Bif projects
- [Test Suite](Documents/TEST_SUMMARY.md) - Test coverage and running tests
- [Changelog](Documents/CHANGELOG.md) - Version history and changes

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
- `copyFileWithReplace(src, dest)` - Copy file, replacing destination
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

## Requirements

- Python 3.10 or later
- GitPython >= 3.1.0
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
