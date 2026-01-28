# PyKit ModelBase Skill

This skill teaches you how to create and maintain Python classes using PyKit's metaclass-based JSON configuration system. Use this knowledge when working with codebases that depend on PyKit.

## Overview

PyKit provides a metaclass-based system that converts JSON5 configuration files into strongly-typed Python class instances. The core components are:

- **`JSONMeta`** - The metaclass that processes class definitions
- **`ModelBase`** - The base class that provides JSON parsing capabilities
- **`ALLOWED_JSON_KEYS`** - A class variable that defines the JSON schema

## Quick Reference

```python
from pykit import ModelBase, JSONMeta

class MyConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'mypackage',  # Modules to search for class definitions
        1: [                      # Version 1 schema
            {'key': 'name', 'cls': 'str'},
            {'key': 'count', 'cls': 'int', 'default': 0},
            {'key': 'items', 'cls': 'list', 'valuecls': 'str', 'default': []},
        ]
    }

# Instantiate from file
config = MyConfig(config='path/to/config.json5')

# Or from dict/JSON string
config = MyConfig(json={'name': 'example', 'count': 5})

# Access attributes
name = config.get_name()       # Getter method
config.set_count(10)           # Setter method
value = config._name           # Direct private attribute access
```

## ALLOWED_JSON_KEYS Structure

The `ALLOWED_JSON_KEYS` class variable is a dictionary with:

### Special Keys

| Key | Purpose |
|-----|---------|
| `'modules'` | Colon-separated module names for class lookup (e.g., `'pykit:myapp.models'`) |
| `'pinned'` | Maximum schema version to process (optional) |

### Version Numbers (1, 2, 3, ...)

Each numeric key defines a schema version. Values are lists of key definitions.

### Key Definition Fields

Each key definition is a dictionary with these fields:

| Field | Required | Description |
|-------|----------|-------------|
| `'key'` | Yes | The JSON key name |
| `'cls'` | Yes | Python type: `'str'`, `'int'`, `'float'`, `'bool'`, `'list'`, `'dict'`, or a class name |
| `'valuecls'` | For collections | Element type for `list` or value type for `dict` |
| `'default'` | No | Default value if key is missing from JSON |

## Type Specifications

### Primitives

```python
{'key': 'name', 'cls': 'str'},
{'key': 'count', 'cls': 'int', 'default': 0},
{'key': 'ratio', 'cls': 'float', 'default': 1.0},
{'key': 'enabled', 'cls': 'bool', 'default': True},
```

### Typed Collections

```python
# List of strings
{'key': 'tags', 'cls': 'list', 'valuecls': 'str', 'default': []},

# Dict with string keys and int values
{'key': 'scores', 'cls': 'dict', 'valuecls': 'int', 'default': {}},

# List of custom objects
{'key': 'items', 'cls': 'list', 'valuecls': 'Item', 'default': []},
```

### Nested Model Classes

```python
# Single nested model
{'key': 'database', 'cls': 'DatabaseConfig'},

# List of nested models
{'key': 'servers', 'cls': 'list', 'valuecls': 'ServerConfig', 'default': []},
```

### Union Types (Or'ed Types)

```python
# Value can be str or int
{'key': 'id', 'cls': 'str|int'},
```

## Schema Versioning

Use numeric keys for backward-compatible schema evolution:

```python
ALLOWED_JSON_KEYS = {
    'modules': 'pykit',
    1: [
        # Original schema
        {'key': 'name', 'cls': 'str'},
        {'key': 'port', 'cls': 'int', 'default': 80},
    ],
    2: [
        # Version 2 additions
        {'key': 'timeout', 'cls': 'int', 'default': 30},
        {'key': 'retries', 'cls': 'int', 'default': 3},
    ],
    3: [
        # Version 3: override default from v1
        {'key': 'port', 'cls': 'int', 'default': 8080},
        {'key': 'ssl_enabled', 'cls': 'bool', 'default': False},
    ]
}
```

Processing order: v1 -> v2 -> v3. Later versions can override earlier definitions.

### Runtime Version Filtering with `dsl_version`

Control which schema versions are active at runtime using the `dsl_version` parameter:

```python
# V1 app - ignores v2+ keys from JSON
config = MyConfig(json=data, dsl_version=1)

# V2 app - sees v1 and v2 keys from JSON
config = MyConfig(json=data, dsl_version=2)

# Default - sees all versions
config = MyConfig(json=data)  # dsl_version defaults to sys.maxsize
```

**How It Works:** At parse time, PyKit compares each attribute's schema version to the instance's `dsl_version`. If `schema_version > dsl_version`, the JSON value is ignored and the schema default is used instead.

**Example:**

```json5
// config.json5 - Contains v3 features
{
    name: "MyApp",
    port: 9000,
    timeout: 60,      // v2 key
    ssl_enabled: true  // v3 key
}
```

```python
# V1 app reading v3 config
config_v1 = MyConfig(config='config.json5', dsl_version=1)
# Gets: name="MyApp", port=9000 (from JSON)
# Ignores: timeout (uses default 30), ssl_enabled (uses default False)

# V2 app reading v3 config
config_v2 = MyConfig(config='config.json5', dsl_version=2)
# Gets: name="MyApp", port=9000, timeout=60 (from JSON)
# Ignores: ssl_enabled (uses default False)
```

**This enables:** Deploy one config file to all environments. Each application version automatically reads only the keys it understands.

## Include Directives

### JSON-Level Includes

Use in JSON input to include other configuration files:

```json5
{
    // All listed files must exist
    __include__: ["@base.json5", "@required.json5"],

    // First existing file is used
    __include_one__: ["@local.json5", "@defaults.json5"],

    // All existing files loaded, missing silently skipped
    __include_some__: ["@plugin-a.json5", "@plugin-b.json5"],

    name: "MyApp"
}
```

The `@` prefix resolves paths relative to `ModelBase.TEMPLATEDIR`.

### Schema-Level Includes

Bake automatic includes into the class definition:

```python
ALLOWED_JSON_KEYS = {
    'modules': 'pykit',
    1: [
        # All instances auto-include this file
        {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
         'default': ['@app-defaults.json5']},

        # Optional plugins checked for all instances
        {'key': '__include_some__', 'cls': 'list', 'valuecls': 'str',
         'default': ['@plugins/auth.json5', '@plugins/cache.json5']},

        {'key': 'name', 'cls': 'str'},
    ]
}
```

### Processing Order

1. Schema-level includes (by version order: v1 -> v2 -> ...)
2. JSON-level includes (in order encountered)
3. Direct JSON values (highest priority)

## Override Operator

Use `!` suffix to replace instead of merge:

```json5
{
    __include__: "@base.json5",

    // Default: merges with included value
    tags: ["custom"],           // Results in ["base", "tags", "custom"]

    // Override: replaces entirely
    "tags!": ["only-this"],     // Results in ["only-this"]
}
```

## Generated Methods

For each key in `ALLOWED_JSON_KEYS`, the metaclass generates:

| Method/Attribute | Purpose |
|------------------|---------|
| `get_<key>()` | Returns the attribute value |
| `set_<key>(value)` | Sets the attribute value |
| `_<key>` | Private attribute holding the value |
| `_<key>__class` | Class metadata (the `cls` value) |
| `_<key>__vclass` | Value class metadata (the `valuecls` value, if specified) |

### Custom Getters/Setters

You can override generated methods:

```python
class MyConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        1: [{'key': 'value', 'cls': 'int', 'default': 0}]
    }

    def get_value(self):
        # Custom logic
        return self._value * 2

    def set_value(self, v):
        # Custom validation
        if v < 0:
            raise ValueError("Value must be non-negative")
        self._value = v
```

## Instantiation Modes

```python
# From JSON5 file
config = MyConfig(config='path/to/config.json5')

# From JSON string
config = MyConfig(json='{"name": "test"}')

# From dict (kwarg)
config = MyConfig(json={'name': 'test'})

# From dict (positional)
config = MyConfig({'name': 'test'})

# Empty (uses all defaults)
config = MyConfig()

# With dsl_version (runtime filtering)
config = MyConfig(config='config.json5', dsl_version=2)
```

**dsl_version parameter:** Controls which schema versions are active for this instance. Attributes from higher versions are ignored at parse time and use schema defaults instead.

## JSON5 Support

PyKit uses JSON5, which supports:

```json5
{
    // Single-line comments
    unquoted_key: "value",        // Unquoted keys
    'single_quoted': 'string',    // Single quotes
    trailing_comma: true,         // Trailing commas OK
    /* Multi-line
       comments */
}
```

## Complete Example

```python
from pykit import ModelBase, JSONMeta

class DatabaseConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'pykit',
        1: [
            {'key': 'host', 'cls': 'str', 'default': 'localhost'},
            {'key': 'port', 'cls': 'int', 'default': 5432},
            {'key': 'name', 'cls': 'str'},
        ]
    }

class ServerConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'pykit:myapp.models',
        1: [
            # Schema-level defaults
            {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
             'default': ['@server-defaults.json5']},

            {'key': 'name', 'cls': 'str'},
            {'key': 'host', 'cls': 'str', 'default': '0.0.0.0'},
            {'key': 'port', 'cls': 'int', 'default': 8080},
            {'key': 'debug', 'cls': 'bool', 'default': False},

            # Typed collections
            {'key': 'allowed_origins', 'cls': 'list', 'valuecls': 'str', 'default': []},
            {'key': 'headers', 'cls': 'dict', 'valuecls': 'str', 'default': {}},

            # Nested model
            {'key': 'database', 'cls': 'DatabaseConfig'},
        ],
        2: [
            # Version 2 additions
            {'key': 'ssl_enabled', 'cls': 'bool', 'default': False},
            {'key': 'ssl_cert', 'cls': 'str', 'default': None},
        ]
    }

    def is_secure(self):
        """Custom method using generated getters."""
        return self.get_ssl_enabled() and self.get_ssl_cert()
```

```json5
// server.json5
{
    name: "ProductionServer",
    port: 443,

    database: {
        host: "db.example.com",
        port: 5432,
        name: "myapp_prod"
    },

    allowed_origins: [
        "https://myapp.com",
        "https://api.myapp.com"
    ],

    ssl_enabled: true,
    ssl_cert: "/etc/ssl/cert.pem"
}
```

```python
# Usage
config = ServerConfig(config='server.json5')

print(config.get_name())                    # "ProductionServer"
print(config.get_port())                    # 443
print(config.get_database().get_host())     # "db.example.com"
print(config.is_secure())                   # True
```

## Exception Handling

PyKit provides specific exceptions:

```python
from pykit import ModelException, InvalidJSONException

try:
    config = MyConfig(config='bad.json5')
except InvalidJSONException as e:
    # JSON syntax error with line/char info
    print(f"Parse error at line {e.lineno}, char {e.charno}")
    print(f"Context: {e.fragment}")
except ModelException as e:
    # Schema/attribute errors
    print(f"Model error: {e}")
```

## Best Practices

1. **Always specify defaults** for optional fields to avoid None checks
2. **Use `'modules'`** to specify where to find custom classes
3. **Use schema versioning** for backward-compatible evolution
4. **Use `dsl_version` parameter** to enable multiple app versions to read the same config files
5. **Use schema-level includes** for framework defaults
6. **Use `__include_one__`** for environment-specific configs (local -> staging -> prod)
7. **Use `__include_some__`** for optional plugin discovery
8. **Document your schema** in class docstrings, including version history
9. **Use JSON5** for human-readable configs (comments, trailing commas)
10. **Test with different `dsl_version` values** to ensure backward compatibility works

## Common Patterns

### Environment-Specific Configuration

```python
ALLOWED_JSON_KEYS = {
    1: [
        {'key': '__include_one__', 'cls': 'list', 'valuecls': 'str',
         'default': ['@config.local.json5', '@config.staging.json5', '@config.prod.json5']},
        # ... other keys
    ]
}
```

### Plugin Discovery

```python
ALLOWED_JSON_KEYS = {
    1: [
        {'key': '__include_some__', 'cls': 'list', 'valuecls': 'str',
         'default': ['@plugins/auth.json5', '@plugins/cache.json5', '@plugins/logging.json5']},
        {'key': 'plugins_enabled', 'cls': 'list', 'valuecls': 'str', 'default': []},
    ]
}
```

### Layered Configuration

```python
ALLOWED_JSON_KEYS = {
    1: [
        # Base layer
        {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
         'default': ['@base-defaults.json5']},
    ],
    2: [
        # Environment layer
        {'key': '__include_one__', 'cls': 'list', 'valuecls': 'str',
         'default': ['@env/local.json5', '@env/prod.json5']},
    ],
}
# Runtime JSON can then add more overrides
```

## Debugging

Enable verbose logging to see parsing details:

```python
import logging
logging.getLogger('ModelBase').setLevel(logging.DEBUG)
```

This shows:
- File loading order
- Include directive processing
- Class/module lookups
- DOM parsing steps
