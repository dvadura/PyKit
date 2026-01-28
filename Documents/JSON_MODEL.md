# PyKit JSON Model System

This document describes how PyKit's JSON-to-Python-class conversion system works, including the `ALLOWED_JSON_KEYS` specification, versioning, include directives, and merge behavior.

## Overview

PyKit provides a metaclass-based system (`JSONMeta`) that converts JSON/JSON5 configuration files into strongly-typed Python class instances. The system supports:

- **Typed attributes** with automatic getter/setter generation
- **Versioned schemas** for backward-compatible evolution
- **Include directives** for modular configuration
- **Merge/override behavior** for configuration layering
- **JSON5 syntax** for more readable configuration files

## Basic Usage

```python
from pykit import ModelBase, JSONMeta

class AppConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'pykit',
        1: [
            {'key': 'app_name', 'cls': 'str'},
            {'key': 'debug', 'cls': 'bool', 'default': False},
            {'key': 'port', 'cls': 'int', 'default': 8080},
        ]
    }

# Load from JSON5 file
config = AppConfig(config='app.json5')

# Or from dict
config = AppConfig(json={'app_name': 'MyApp', 'debug': True})

# Access typed attributes
print(config.get_app_name())  # 'MyApp'
print(config.get_debug())     # True
print(config.get_port())      # 8080 (default)
```

## ALLOWED_JSON_KEYS Structure

The `ALLOWED_JSON_KEYS` class variable defines the schema for JSON parsing:

```python
ALLOWED_JSON_KEYS = {
    'modules': 'module1:module2',  # Colon-separated modules for class lookup
    'pinned' : <int>,              # max version to configure in the meta class [1 ... <int>]
    1: [...],  # Version 1 keys
    2: [...],  # Version 2 keys (additions/modifications)
}
```
When pinned is present it sets the maximum version that the object will be configured for from the ALLOWED_JSON_KEYS
dictionary.

### Key Definitions

Each key in the version array is a dictionary with these fields:

| Field | Required | Description |
|-------|----------|-------------|
| `key` | Yes | The JSON key name |
| `cls` | Yes | The Python type: `'str'`, `'int'`, `'float'`, `'bool'`, `'list'`, `'dict'`, or a class name |
| `valuecls` | For collections | Element type for `list` or value type for `dict` |
| `default` | No | Default value if key is missing from JSON |

### Examples

```python
ALLOWED_JSON_KEYS = {
    'modules': 'pykit:myapp.models',
    1: [
        # Primitives
        {'key': 'name', 'cls': 'str'},
        {'key': 'count', 'cls': 'int', 'default': 0},
        {'key': 'ratio', 'cls': 'float', 'default': 1.0},
        {'key': 'enabled', 'cls': 'bool', 'default': True},

        # Typed list - all elements must be strings
        {'key': 'tags', 'cls': 'list', 'valuecls': 'str', 'default': []},

        # Typed dict - string keys, int values
        {'key': 'scores', 'cls': 'dict', 'valuecls': 'int', 'default': {}},

        # Custom class - looked up in 'modules'
        {'key': 'logger', 'cls': 'Logger'},

        # Nested model class
        {'key': 'database', 'cls': 'DatabaseConfig'},
    ]
}
```

## Versioning System

The numeric keys in `ALLOWED_JSON_KEYS` represent schema versions. This enables backward-compatible schema evolution.
Developpers can and should indicate schema evolution by placing new attributes into separate versions. They can pin
a class to a lower version until the new schema elements are fully implemented.

### How Versioning Works

```python
ALLOWED_JSON_KEYS = {
    'modules': 'pykit',
    'pinned' : <int>,   # Optional, configures this object with versions [1 ... <int>]
    1: [
        # Original schema (version 1)
        {'key': 'name', 'cls': 'str'},
        {'key': 'port', 'cls': 'int', 'default': 80},
    ],
    2: [
        # Version 2 additions
        {'key': 'timeout', 'cls': 'int', 'default': 30},
        {'key': 'retries', 'cls': 'int', 'default': 3},
    ],
    3: [
        # Version 3 additions
        {'key': 'ssl_enabled', 'cls': 'bool', 'default': False},
    ]
}
```

By default, all versions are processed in order (1, 2, 3, ...), with later versions able to override earlier 
definitions. When you pin an object to a version, say 2, then only attributes defined in version 1, and 2 will
be added to the object's meta-class. That is any attributes defined in versions >= 3 will not be configured
and will be unavailable in instances of the configured class.

### Runtime Version Control with `dsl_version`

PyKit provides runtime filtering of schema attributes via the `dsl_version` parameter. This enables true backward compatibility where applications can control which schema versions they support at runtime.

**Two Ways to Specify DSL Version:**

1. **In JSON Configuration** (most common):
```json5
{
    dsl_version: 2,  // Only parse keys from schema version 1 and 2
    name: "LegacyApp",
    port: 8080
}
```

2. **At Instantiation Time** (programmatic control):
```python
# Version 1 app - ignores v2+ keys
config = AppConfig(json=json_data, dsl_version=1)

# Version 2 app - sees v1 and v2 keys
config = AppConfig(json=json_data, dsl_version=2)

# Default - sees all schema versions
config = AppConfig(json=json_data)  # dsl_version defaults to sys.maxsize
```

**How Runtime Filtering Works:**

At parse time, PyKit checks each attribute's `_{key}__schema_version` and compares it to the instance's `dsl_version`:

```
if attribute_schema_version > instance_dsl_version:
    # Skip setting this attribute from JSON
    # Use schema default instead
```

**Example - Schema Evolution with Runtime Filtering:**

```python
class AppConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        1: [
            {'key': 'name', 'cls': 'str'},
            {'key': 'port', 'cls': 'int', 'default': 8080},
        ],
        2: [
            {'key': 'timeout', 'cls': 'int', 'default': 30},  # New in v2
        ],
        3: [
            {'key': 'ssl_enabled', 'cls': 'bool', 'default': False},  # New in v3
        ]
    }
```

```json5
// config-v3.json5 - Contains all features
{
    name: "MyApp",
    port: 9000,
    timeout: 60,
    ssl_enabled: true
}
```

```python
# V1 application reading v3 config
config_v1 = AppConfig(config='config-v3.json5', dsl_version=1)
# Gets: name="MyApp", port=9000
# Ignores: timeout (uses default 30), ssl_enabled (uses default False)
# JSON values for v2+ keys are IGNORED, schema defaults used instead

# V2 application reading v3 config
config_v2 = AppConfig(config='config-v3.json5', dsl_version=2)
# Gets: name="MyApp", port=9000, timeout=60 (from JSON)
# Ignores: ssl_enabled (uses default False)

# V3 application reading v3 config
config_v3 = AppConfig(config='config-v3.json5', dsl_version=3)
# Gets: All values from JSON
```

**Benefits of Runtime Filtering:**

| Scenario | Behavior | Benefit |
|----------|----------|---------|
| Old app + Old config | All values parsed | Works normally |
| Old app + New config | New keys ignored at parse time | **Backward compatible** |
| New app + Old config | Missing keys use defaults | **Forward compatible** |
| New app + New config | All values parsed | Works normally |

**This future-proofs applications:**
- Old applications ignore new configuration keys automatically
- No errors thrown when old apps read new configs
- Schema can evolve without breaking existing deployments
- Applications upgrade incrementally by changing `dsl_version`

### Version Override Behavior

When multiple versions define the same key, later versions override earlier ones **at schema definition time**:

```python
ALLOWED_JSON_KEYS = {
    1: [{'key': 'timeout', 'cls': 'int', 'default': 30}],
    2: [{'key': 'timeout', 'cls': 'int', 'default': 60}],  # Overrides v1 default
}
```

**Important: Schema vs Runtime Behavior**

- **Schema Time (Class Definition)**: Version 2 wins the override, schema default becomes 60
- **Runtime (Instance Creation)**: `dsl_version` controls which values are set from JSON

```python
# Schema has timeout defined in v1 (overridden by v2)
# The schema's default is 60 (from v2 override)
# But the attribute's __schema_version is 2 (last definition)

# V1 app with JSON
config = AppConfig(json={'timeout': 100}, dsl_version=1)
# timeout = 60 (schema default, NOT 100 from JSON)
# Because schema_version(2) > dsl_version(1), JSON value is ignored

# V2 app with JSON
config = AppConfig(json={'timeout': 100}, dsl_version=2)
# timeout = 100 (from JSON)
# Because schema_version(2) <= dsl_version(2), JSON value is used
```

**Key Insight:** Version overrides affect the schema metadata (`__schema_version`), which then controls runtime filtering

## JSON5 Support

PyKit uses JSON5, a superset of JSON that's more human-friendly:

```json5
{
    // Comments are allowed
    app_name: "MyApp",        // Unquoted keys
    debug: true,
    servers: [
        "localhost",
        "192.168.1.1",        // Trailing commas OK
    ],
    /* Multi-line
       comments too */
}
```

### JSON5 Features

| Feature | JSON | JSON5 |
|---------|------|-------|
| Unquoted keys | ❌ | ✅ `name: "value"` |
| Single-line comments | ❌ | ✅ `// comment` |
| Multi-line comments | ❌ | ✅ `/* comment */` |
| Trailing commas | ❌ | ✅ `[1, 2, 3,]` |
| Single-quoted strings | ❌ | ✅ `'string'` |
| Multi-line strings | ❌ | ✅ (with escapes) |

## Override Operator (`key!`)

When merging configurations, values are combined by default. Use the `!` suffix to **replace** instead of merge:

### Default Merge Behavior

```json5
// base.json5
{
    tags: ["core", "stable"],
    settings: {timeout: 30, retries: 3}
}

// app.json5
{
    __include__: "@base.json5",
    tags: ["custom"],           // Extends: ["core", "stable", "custom"]
    settings: {timeout: 60}     // Merges: {timeout: 60, retries: 3}
}
```

### Override with `!` Suffix

```json5
// app.json5
{
    __include__: "@base.json5",
    "tags!": ["custom"],        // Replaces: ["custom"]
    "settings!": {timeout: 60}  // Replaces: {timeout: 60}
}
```

The `!` suffix tells the parser to **replace the entire value** rather than merge with the existing value.

### Use Cases

- **Reset to clean state**: Override inherited defaults completely
- **Remove inherited values**: Replace with empty list/dict
- **Explicit replacement**: When merge behavior isn't desired

```json5
{
    __include__: "@defaults.json5",

    // Keep some defaults, override others
    "plugins!": [],              // Clear all default plugins
    extra_paths: ["/custom"],    // Add to default paths
}
```

## Include Directives

Include directives allow modular, layered configurations.

### Three Include Variants

| Directive | Behavior | Use Case |
|-----------|----------|----------|
| `__include__` | All files required | Base configuration that must exist |
| `__include_one__` | First existing file | Environment-specific overrides |
| `__include_some__` | All existing files | Optional plugins/extensions |

### `__include__` / `__include_all__`

All listed files **must exist**. Raises `ModelException` if any file is missing.

```json5
{
    __include__: "@base.json5",  // Single file
    // or
    __include__: ["@base.json5", "@required.json5"],  // Multiple files

    app_name: "MyApp"
}
```

### `__include_one__`

Loads the **first existing file** from the list. Useful for environment-specific configuration:

```json5
{
    // Tries each file in order, uses first one found
    __include_one__: [
        "@config.local.json5",    // Developer overrides (if exists)
        "@config.staging.json5",  // Staging config (if exists)
        "@config.prod.json5"      // Production fallback
    ],

    app_name: "MyApp"
}
```

Raises `ModelException` only if **no file** in the list exists.

### `__include_some__`

Loads **all files that exist**, silently skips missing files:

```json5
{
    __include_some__: [
        "@core.json5",           // Always exists
        "@plugin-auth.json5",    // Optional plugin
        "@plugin-cache.json5",   // Optional plugin
        "@local-overrides.json5" // Developer-specific (may not exist)
    ],

    app_name: "MyApp"
}
```

**Never raises an error** for missing files - even if all files are missing.

### Template Directory Prefix (`@`)

The `@` prefix resolves paths relative to `ModelBase.TEMPLATEDIR`:

```python
# Set template directory
ModelBase.TEMPLATEDIR = '/app/config/templates'

# In JSON: @base.json5 resolves to /app/config/templates/base.json5
```

Without `@`, paths are relative to the current working directory or absolute.

## Default Include Behavior

Applications can bake in automatic includes by setting default values for include keys:

```python
class AppConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'pykit',
        1: [
            # Auto-include base config for all instances
            {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
             'default': ['@app-defaults.json5']},

            # Optional plugins always checked
            {'key': '__include_some__', 'cls': 'list', 'valuecls': 'str',
             'default': ['@plugins/auth.json5', '@plugins/cache.json5']},

            {'key': 'app_name', 'cls': 'str'},
            {'key': 'debug', 'cls': 'bool', 'default': False},
        ]
    }
```

Now every `AppConfig` instance automatically:
1. Includes `@app-defaults.json5` (required)
2. Checks for optional plugin configs
3. Then applies the user's JSON on top

This is useful for:
- **Framework defaults**: Ensure base configuration is always loaded
- **Plugin discovery**: Automatically load available plugins
- **Convention over configuration**: Sensible defaults out of the box

## Include Processing Internals

Understanding how includes are processed helps when debugging complex configurations or designing layered schema systems.

### Two Sources of Include Directives

Include directives can come from two distinct sources, processed in a specific order:

1. **Schema-level includes**: Defined in `ALLOWED_JSON_KEYS` as part of the class definition
2. **JSON-level includes**: Specified directly in the JSON input at runtime

```
┌─────────────────────────────────────────────────────────────────────┐
│                     Include Processing Order                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  1. Schema-level includes (from ALLOWED_JSON_KEYS)                  │
│     └── Processed by __process_schema_include_directives()          │
│         └── Sorted by version number (1, 2, 3, ...)                 │
│             └── Within each version: __include__ → __include_one__  │
│                                       → __include_some__            │
│                                                                      │
│  2. JSON-level includes (from input JSON/file)                      │
│     └── Processed during __parse_dom__() iteration                  │
│         └── Processed in order encountered in JSON                  │
│                                                                      │
│  3. Regular JSON attributes                                          │
│     └── Applied last, can override included values                  │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### Schema-Level Includes (Version-Keyed)

When you define include directives in `ALLOWED_JSON_KEYS`, they are stored in version-keyed dictionaries and processed **before** any JSON input is parsed:

```python
class AppConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'pykit',
        1: [
            # Version 1 schema includes - processed first
            {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
             'default': ['@v1-base.json5']},
        ],
        2: [
            # Version 2 schema includes - processed second
            {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
             'default': ['@v2-features.json5']},
            {'key': '__include_some__', 'cls': 'list', 'valuecls': 'str',
             'default': ['@optional-v2-plugin.json5']},
        ],
    }
```

Processing order for the above:
1. Load `@v1-base.json5` (version 1, `__include__`)
2. Load `@v2-features.json5` (version 2, `__include__`)
3. Try to load `@optional-v2-plugin.json5` (version 2, `__include_some__`)
4. Then process the actual JSON input

This enables **schema evolution with default includes**:
- Version 1 applications get v1 defaults
- Version 2 applications get both v1 and v2 defaults
- Each version can layer its own required/optional includes

### JSON-Level Includes (Runtime)

Include directives in the JSON itself are processed during DOM parsing, after schema-level includes:

```json5
{
    // These are processed AFTER schema-level includes
    __include__: ["@runtime-config.json5"],
    __include_one__: ["@local.json5", "@defaults.json5"],

    app_name: "MyApp"  // Applied last
}
```

### Internal Constants

The include system uses constants defined in `JSONMeta` for consistency:

```python
# Include directive names (used in ALLOWED_JSON_KEYS and JSON input)
JSONMeta.INCLUDE      = '__include__'
JSONMeta.INCLUDE_ALL  = '__include_all__'
JSONMeta.INCLUDE_ONE  = '__include_one__'
JSONMeta.INCLUDE_SOME = '__include_some__'

# Version-keyed storage names (internal)
JSONMeta.VERSION_INCLUDE      = '__version_include'
JSONMeta.VERSION_INCLUDE_ONE  = '__version_include_one'
JSONMeta.VERSION_INCLUDE_SOME = '__version_include_some'
```

The `_INCLUDE_ROUTING` dictionary maps include directives to their version-keyed storage:

```python
JSONMeta._INCLUDE_ROUTING = {
    INCLUDE: VERSION_INCLUDE,           # __include__ → __version_include
    INCLUDE_ALL: VERSION_INCLUDE,       # __include_all__ → __version_include
    INCLUDE_ONE: VERSION_INCLUDE_ONE,   # __include_one__ → __version_include_one
    INCLUDE_SOME: VERSION_INCLUDE_SOME, # __include_some__ → __version_include_some
}
```

### Recursive Include Processing

When an included file itself contains include directives, the process recurses:

```
app.json5
├── __include__: @base.json5
│   ├── __include__: @core.json5      ← Nested include
│   │   └── (core settings loaded)
│   └── (base settings loaded)
└── (app settings loaded)
```

The `_default_include_processed` flag prevents schema-level includes from being re-processed during recursive `__parse_dom__` calls. This ensures:
- Schema includes run exactly once per instance
- JSON includes in nested files are processed normally
- No infinite loops from circular includes

### Debugging Include Processing

Enable verbose logging to see include processing:

```python
import logging
logging.getLogger('ModelBase').setLevel(logging.DEBUG)

# Now instantiation shows include order:
# Parsing file: /app/config/v1-base.json5
#  -- Parsing file: /app/config/core.json5
# Parsing file: /app/config/app.json5
```

## Merge Order and Precedence

When includes and local values combine, the order is:

1. **Defaults** from `ALLOWED_JSON_KEYS` (lowest priority)
2. **Included files** in order listed
3. **Local JSON values** (highest priority)

```json5
// Result: local values override includes, includes override defaults
{
    __include__: ["@base.json5", "@overrides.json5"],
    app_name: "FinalValue"  // This wins
}
```

For the same key across multiple includes, **later includes override earlier ones**.

## Generated Methods

For each key in `ALLOWED_JSON_KEYS`, the metaclass generates:

| Method | Purpose |
|--------|---------|
| `get_<key>()` | Returns the value |
| `set_<key>(value)` | Sets the value |
| `_<key>` | Private attribute holding the value |

```python
config.get_app_name()      # Getter
config.set_app_name("X")   # Setter
config._app_name           # Direct attribute access
```

You can override these by defining your own methods in the class.

## Complete Example

```python
from pykit import ModelBase, JSONMeta

class ServerConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'pykit:myapp.models',
        1: [
            # Auto-include defaults
            {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
             'default': ['@server-defaults.json5']},

            # Core settings
            {'key': 'name', 'cls': 'str'},
            {'key': 'host', 'cls': 'str', 'default': 'localhost'},
            {'key': 'port', 'cls': 'int', 'default': 8080},
            {'key': 'debug', 'cls': 'bool', 'default': False},

            # Collections
            {'key': 'allowed_origins', 'cls': 'list', 'valuecls': 'str', 'default': []},
            {'key': 'headers', 'cls': 'dict', 'valuecls': 'str', 'default': {}},
        ],
        2: [
            # Version 2 additions
            {'key': 'ssl_enabled', 'cls': 'bool', 'default': False},
            {'key': 'ssl_cert', 'cls': 'str', 'default': None},
            {'key': 'ssl_key', 'cls': 'str', 'default': None},
        ]
    }

    def is_secure(self):
        """Custom method using generated getters."""
        return self.get_ssl_enabled() and self.get_ssl_cert()
```

```json5
// server.json5
{
    dsl_version: 2,  // Use version 2 schema

    name: "ProductionServer",
    host: "0.0.0.0",
    port: 443,

    // Override defaults completely
    "allowed_origins!": [
        "https://myapp.com",
        "https://api.myapp.com"
    ],

    // Merge with defaults
    headers: {
        "X-Frame-Options": "DENY"
    },

    // Version 2 features
    ssl_enabled: true,
    ssl_cert: "/etc/ssl/cert.pem",
    ssl_key: "/etc/ssl/key.pem",
}
```

```python
# Usage
config = ServerConfig(config='server.json5')

print(config.get_name())           # "ProductionServer"
print(config.get_port())           # 443
print(config.get_ssl_enabled())    # True
print(config.is_secure())          # True
```

## Summary

| Feature | Description                                                  |
|---------|--------------------------------------------------------------|
| **ALLOWED_JSON_KEYS** | Schema definition with typed keys                            |
| **Versioning** | Numeric keys (1, 2, 3...) for schema evolution               |
| **dsl_version** | JSON field to indicate config file schema version compliance |
| **JSON5** | Human-friendly syntax with comments, unquoted keys           |
| **`key!` override** | Replace value instead of merge                               |
| **`__include__`** | Required file includes                                       |
| **`__include_one__`** | First-match file include                                     |
| **`__include_some__`** | Optional file includes                                       |
| **`@` prefix** | Template directory resolution                                |
| **Default includes** | Bake automatic includes into schema                          |
