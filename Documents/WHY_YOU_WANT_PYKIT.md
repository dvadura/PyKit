# Why You Want PyKit

Every python program that requires configuration either parses JSON, YAML, or some other DSL. PyKit is designed
to make JSON based config parsing into instances of model classes as painless as possible.

## The Problem: JSON Configuration with Python

Almost every application needs configuration. JSON is a popular format, but parsing it in Python requires significant boilerplate code.

Let's say you need a configuration like this:

```json5
{
    app_name: "MyWebApp",
    host: "localhost",
    port: 8080,
    debug: false,
    allowed_origins: ["http://localhost:3000"],
    database: {
        host: "db.example.com",
        port: 5432,
        name: "myapp",
        pool_size: 10
    },
    features: {
        auth_enabled: true,
        cache_enabled: false
    }
}
```

## Without PyKit: Manual Parsing

Here's what you typically write to handle this configuration properly:

```python
import json
from pathlib import Path
from typing import List, Dict, Any, Optional


class DatabaseConfig:
    """Database configuration."""

    def __init__(self, data: dict):
        self._host: str = data.get('host', 'localhost')
        self._port: int = data.get('port', 5432)
        self._name: str = data.get('name', 'app')
        self._pool_size: int = data.get('pool_size', 5)

        # Type validation
        if not isinstance(self._host, str):
            raise TypeError(f"database.host must be str, got {type(self._host)}")
        if not isinstance(self._port, int):
            raise TypeError(f"database.port must be int, got {type(self._port)}")
        if not isinstance(self._name, str):
            raise TypeError(f"database.name must be str, got {type(self._name)}")
        if not isinstance(self._pool_size, int):
            raise TypeError(f"database.pool_size must be int, got {type(self._pool_size)}")

    @property
    def host(self) -> str:
        return self._host

    @property
    def port(self) -> int:
        return self._port

    @property
    def name(self) -> str:
        return self._name

    @property
    def pool_size(self) -> int:
        return self._pool_size


class FeaturesConfig:
    """Feature flags configuration."""

    def __init__(self, data: dict):
        self._auth_enabled: bool = data.get('auth_enabled', False)
        self._cache_enabled: bool = data.get('cache_enabled', False)

        # Type validation
        if not isinstance(self._auth_enabled, bool):
            raise TypeError(f"features.auth_enabled must be bool")
        if not isinstance(self._cache_enabled, bool):
            raise TypeError(f"features.cache_enabled must be bool")

    @property
    def auth_enabled(self) -> bool:
        return self._auth_enabled

    @property
    def cache_enabled(self) -> bool:
        return self._cache_enabled


class AppConfig:
    """Main application configuration."""

    def __init__(self, config_path: Optional[str] = None, data: Optional[dict] = None):
        if config_path:
            path = Path(config_path)
            if not path.exists():
                raise FileNotFoundError(f"Config file not found: {config_path}")
            with open(path) as f:
                data = json.load(f)

        if data is None:
            data = {}

        # Parse each field with defaults and validation
        self._app_name: str = data.get('app_name', 'App')
        self._host: str = data.get('host', 'localhost')
        self._port: int = data.get('port', 8080)
        self._debug: bool = data.get('debug', False)
        self._allowed_origins: List[str] = data.get('allowed_origins', [])

        # Type validation for primitives
        if not isinstance(self._app_name, str):
            raise TypeError(f"app_name must be str, got {type(self._app_name)}")
        if not isinstance(self._host, str):
            raise TypeError(f"host must be str, got {type(self._host)}")
        if not isinstance(self._port, int):
            raise TypeError(f"port must be int, got {type(self._port)}")
        if not isinstance(self._debug, bool):
            raise TypeError(f"debug must be bool, got {type(self._debug)}")

        # Validate list contents
        if not isinstance(self._allowed_origins, list):
            raise TypeError(f"allowed_origins must be list")
        for i, origin in enumerate(self._allowed_origins):
            if not isinstance(origin, str):
                raise TypeError(f"allowed_origins[{i}] must be str")

        # Parse nested objects
        db_data = data.get('database', {})
        if not isinstance(db_data, dict):
            raise TypeError(f"database must be dict")
        self._database = DatabaseConfig(db_data)

        features_data = data.get('features', {})
        if not isinstance(features_data, dict):
            raise TypeError(f"features must be dict")
        self._features = FeaturesConfig(features_data)

    @property
    def app_name(self) -> str:
        return self._app_name

    @property
    def host(self) -> str:
        return self._host

    @property
    def port(self) -> int:
        return self._port

    @property
    def debug(self) -> bool:
        return self._debug

    @property
    def allowed_origins(self) -> List[str]:
        return self._allowed_origins

    @property
    def database(self) -> DatabaseConfig:
        return self._database

    @property
    def features(self) -> FeaturesConfig:
        return self._features


# Usage
config = AppConfig(config_path='config.json')
print(config.app_name)
print(config.database.host)
```

### Issues with The Manual Approach

| Issue | Impact                                                      |
|-------|-------------------------------------------------------------|
| **~120 lines of boilerplate** | Every config class requires repetitive code                 |
| **No include system** | Can't modularize or layer configurations without extra work |
| **No versioning** | Schema changes break existing configs without extra work    |
| **Manual type validation** | Easy to miss cases, inconsistent error messages             |
| **No merge/override** | Can't layer defaults with overrides without extra work      |
| **Maintenance burden** | Adding a field requires changes in multiple locations       |

---

## With PyKit: Declarative Schema

Here's the same configuration with PyKit:

```python
from pykit import ModelBase, JSONMeta


class DatabaseConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        1: [
            {'key': 'host', 'cls': 'str', 'default': 'localhost'},
            {'key': 'port', 'cls': 'int', 'default': 5432},
            {'key': 'name', 'cls': 'str', 'default': 'app'},
            {'key': 'pool_size', 'cls': 'int', 'default': 5},
        ]
    }


class FeaturesConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        1: [
            {'key': 'auth_enabled', 'cls': 'bool', 'default': False},
            {'key': 'cache_enabled', 'cls': 'bool', 'default': False},
        ]
    }


class AppConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'myapp.config',  # Where to find DatabaseConfig, FeaturesConfig
        1: [
            {'key': 'app_name', 'cls': 'str', 'default': 'App'},
            {'key': 'host', 'cls': 'str', 'default': 'localhost'},
            {'key': 'port', 'cls': 'int', 'default': 8080},
            {'key': 'debug', 'cls': 'bool', 'default': False},
            {'key': 'allowed_origins', 'cls': 'list', 'valuecls': 'str', 'default': []},
            {'key': 'database', 'cls': 'DatabaseConfig'},
            {'key': 'features', 'cls': 'FeaturesConfig'},
        ]
    }


# Usage - identical API
config = AppConfig(config='config.json5')
print(config.get_app_name())
print(config.get_database().get_host())
```

### That's it. ~30 lines instead of ~120.

---

## Side-by-Side Comparison

| Aspect | Manual | PyKit |
|--------|--------|-------|
| **Lines of code** | ~120 | ~30 |
| **Type validation** | Manual, error-prone | Automatic |
| **Default values** | Scattered in code | Declared in schema |
| **Nested objects** | Manual instantiation | Automatic |
| **Adding a field** | 3+ code changes | 1 line in schema |
| **JSON5 support** | No | Yes |
| **Include files** | No | Yes |
| **Config versioning** | No | Yes (runtime filtering) |
| **Backward compatibility** | Manual error handling | Automatic (dsl_version) |
| **Merge/override** | No | Yes |
| **IDE autocomplete** | Manual properties | Auto-generated |

---

## Features You Get for Free

### 1. JSON5 Support

```json5
{
    // Development configuration
    app_name: "MyApp",
    debug: true,
    allowed_origins: [
        "http://localhost:3000",
        "http://localhost:8080",  // Trailing comma OK
    ],
}
```

### 2. Include System

```json5
// config.json5
{
    __include__: "@defaults.json5",  // Load base config
    app_name: "Production",          // Override specific values
    debug: false,
}
```

### 3. Environment-Specific Config

```json5
{
    __include_one__: [
        "@config.local.json5",    // Use if exists (dev machine)
        "@config.staging.json5",  // Else try staging
        "@config.prod.json5"      // Else use production
    ],
}
```

### 4. Schema Versioning with Runtime Filtering

PyKit provides **true backward compatibility** through runtime version filtering:

```python
class AppConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        1: [
            # Original fields
            {'key': 'app_name', 'cls': 'str'},
            {'key': 'port', 'cls': 'int', 'default': 8080},
        ],
        2: [
            # Added in version 2
            {'key': 'ssl_enabled', 'cls': 'bool', 'default': False},
        ],
        3: [
            # Added in version 3
            {'key': 'rate_limit', 'cls': 'int', 'default': 1000},
        ]
    }
```

**The Killer Feature:** Old applications automatically ignore new configuration keys:

```json5
// modern-config.json5 - Contains v3 features
{
    app_name: "MyApp",
    port: 3000,
    ssl_enabled: true,    // v2 feature
    rate_limit: 5000       // v3 feature
}
```

```python
# V1 application - ignores v2 and v3 keys automatically
config = AppConfig(config='modern-config.json5', dsl_version=1)
# Gets: app_name, port (from JSON)
# Ignores: ssl_enabled, rate_limit (uses defaults)
# NO ERRORS, NO BREAKAGE

# V2 application - sees v2 keys, ignores v3
config = AppConfig(config='modern-config.json5', dsl_version=2)
# Gets: app_name, port, ssl_enabled (from JSON)
# Ignores: rate_limit (uses default)

# V3 application - sees everything
config = AppConfig(config='modern-config.json5', dsl_version=3)
# Gets: All values from JSON
```

**Result:** Deploy new configs to all environments, each app version reads what it understands

### 5. Override Operator

```json5
{
    __include__: "@defaults.json5",

    // Merge with defaults (extends list)
    allowed_origins: ["https://myapp.com"],

    // Replace entirely (clears defaults)
    "plugins!": ["only-this-plugin"],
}
```

### 6. Layered Configuration with Schema and JSON Includes

PyKit supports two sources of include directives, processed in a specific order to enable powerful configuration layering:

**Processing Order:**
```
Schema includes (v1) → Schema includes (v2) → JSON includes → Direct JSON values
       ↓                      ↓                    ↓                  ↓
   Base defaults        Version additions    Runtime overrides   Final overrides
```

**Schema-Level Includes (Baked into the Class)**

Define includes directly in `ALLOWED_JSON_KEYS` to establish base configuration that every instance receives automatically:

```python
class AppConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'myapp.config',
        1: [
            # Schema v1: Base configuration always loaded first
            {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
             'default': ['@v1-defaults.json5']},
            {'key': '__include_some__', 'cls': 'list', 'valuecls': 'str',
             'default': ['@optional-plugins.json5']},  # Won't fail if missing

            {'key': 'app_name', 'cls': 'str'},
            {'key': 'port', 'cls': 'int', 'default': 8080},
        ],
        2: [
            # Schema v2: Additional defaults loaded after v1
            {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
             'default': ['@v2-features.json5']},

            {'key': 'ssl_enabled', 'cls': 'bool', 'default': False},
        ]
    }
```

**JSON-Level Includes (Runtime Overrides)**

Users can then override or extend schema defaults in their JSON files:

```json5
// app-config.json5
{
    // JSON includes processed AFTER schema includes
    __include__: "@environment/production.json5",

    // Direct values processed last - highest priority
    app_name: "ProductionApp",
    port: 443,
}
```

**Complete Layering Example**

```
@v1-defaults.json5      →  {app_name: "Default", port: 8080, debug: true}
@v2-features.json5      →  {ssl_enabled: false, timeout: 30}
@production.json5       →  {debug: false, ssl_enabled: true}
Direct JSON             →  {app_name: "ProductionApp", port: 443}
                           ─────────────────────────────────────────
Final result            →  {app_name: "ProductionApp", port: 443,
                            debug: false, ssl_enabled: true, timeout: 30}
```

This enables:
- **Framework defaults**: Base config always loaded without user action
- **Schema evolution**: V2 features added without breaking V1 configs
- **Environment layering**: Dev/staging/prod configs override base
- **User customization**: Final JSON values always win

---

## Real-World Example: Before and After

### Before: 200+ Lines of Manual Config Code

```python
# config.py - Manual approach
import json
import os
from pathlib import Path
from typing import List, Dict, Optional, Any

class ServerConfig:
    def __init__(self, data: dict):
        self._host = data.get('host', '0.0.0.0')
        self._port = data.get('port', 8080)
        self._workers = data.get('workers', 4)
        self._timeout = data.get('timeout', 30)
        # ... validation code ...
        # ... 20 more lines of properties ...

class DatabaseConfig:
    def __init__(self, data: dict):
        self._url = data.get('url')
        self._pool_min = data.get('pool_min', 1)
        self._pool_max = data.get('pool_max', 10)
        # ... validation code ...
        # ... 15 more lines of properties ...

class CacheConfig:
    def __init__(self, data: dict):
        self._backend = data.get('backend', 'memory')
        self._ttl = data.get('ttl', 300)
        self._prefix = data.get('prefix', 'app:')
        # ... validation code ...
        # ... 15 more lines of properties ...

class LoggingConfig:
    def __init__(self, data: dict):
        self._level = data.get('level', 'INFO')
        self._format = data.get('format', '%(message)s')
        self._handlers = data.get('handlers', ['console'])
        # ... validation code ...
        # ... 15 more lines of properties ...

class AppConfig:
    _instance = None

    def __init__(self, config_path: str):
        # File loading logic
        # Environment variable overrides
        # Nested object instantiation
        # Validation
        # ... 50+ lines ...

    @classmethod
    def load(cls, path: str) -> 'AppConfig':
        if cls._instance is None:
            cls._instance = cls(path)
        return cls._instance

    # ... 30 more lines of properties and helpers ...
```

### After: 50 Lines with PyKit

```python
# config.py - PyKit approach
from pykit import ModelBase, JSONMeta

class ServerConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {1: [
        {'key': 'host', 'cls': 'str', 'default': '0.0.0.0'},
        {'key': 'port', 'cls': 'int', 'default': 8080},
        {'key': 'workers', 'cls': 'int', 'default': 4},
        {'key': 'timeout', 'cls': 'int', 'default': 30},
    ]}

class DatabaseConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {1: [
        {'key': 'url', 'cls': 'str'},
        {'key': 'pool_min', 'cls': 'int', 'default': 1},
        {'key': 'pool_max', 'cls': 'int', 'default': 10},
    ]}

class CacheConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {1: [
        {'key': 'backend', 'cls': 'str', 'default': 'memory'},
        {'key': 'ttl', 'cls': 'int', 'default': 300},
        {'key': 'prefix', 'cls': 'str', 'default': 'app:'},
    ]}

class LoggingConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {1: [
        {'key': 'level', 'cls': 'str', 'default': 'INFO'},
        {'key': 'format', 'cls': 'str', 'default': '%(message)s'},
        {'key': 'handlers', 'cls': 'list', 'valuecls': 'str', 'default': ['console']},
    ]}

class AppConfig(ModelBase, metaclass=JSONMeta):
    ALLOWED_JSON_KEYS = {
        'modules': 'myapp.config',
        1: [
            {'key': '__include__', 'cls': 'list', 'valuecls': 'str',
             'default': ['@defaults.json5']},
            {'key': 'server', 'cls': 'ServerConfig'},
            {'key': 'database', 'cls': 'DatabaseConfig'},
            {'key': 'cache', 'cls': 'CacheConfig'},
            {'key': 'logging', 'cls': 'LoggingConfig'},
        ]
    }

# Usage
config = AppConfig(config='app.json5')
```

---

## Summary

| Without PyKit | With PyKit |
|---------------|------------|
| Write boilerplate for every field | Declare schema, get everything auto-generated |
| Manual type checking | Automatic type validation |
| No config layering | `__include__`, `__include_one__`, `__include_some__` |
| No versioning | `dsl_version` for backward compatibility |
| JSON only | JSON5 with comments, trailing commas |
| Manual merge logic | Automatic merge, `key!` for override |
| Maintain getters/setters | Auto-generated `get_*()`, `set_*()` |
| ~4x more code | Declarative, minimal code |

**PyKit turns configuration parsing from a maintenance burden into a one-time schema declaration.**
