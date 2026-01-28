# CHANGELOG.md

===============================================================================================
# README Update for DSL Version Runtime Filtering
**Date:** 2026-01-27 :: 12:30:00 (UTC: 2026-01-27 20:30:00)

Updated README.md to highlight the versioning feature and fix broken link.

## Summary

Enhanced the README.md to properly showcase PyKit's backward compatibility features and corrected a broken documentation link that referenced a deleted file.

## Changes to README.md

### Features Section - Enhanced
- Added sub-bullets under "JSON Model System" highlighting key capabilities:
  - Schema versioning with automatic backward compatibility
  - Runtime filtering via `dsl_version` - old apps automatically ignore new config keys
  - Include directives for modular configuration
  - JSON5 support with comments and trailing commas

### Quick Start Section - Added Versioning Example
- New subsection: "Key Feature - Backward Compatible Versioning"
- Practical example showing version 1 and version 2 schemas
- Demonstrates `dsl_version` parameter usage
- Shows how v1 app reads v2 config without errors
- Immediately shows the "killer feature" to new users

### Integration & Advanced Usage - Fixed Broken Link
- **FIXED**: Broken link to deleted `Documents/PYKIT_MODELBASE_SKILL.md`
- **NOW**: Points to correct location `Source/pykit/skills/modelbase.md`
- Ensures users can access the Claude Code skill documentation

## Impact

**Before:**
- Features list didn't mention versioning or backward compatibility
- No Quick Start example showing the versioning feature
- Broken link to deleted skill file

**After:**
- Versioning highlighted as a key feature in the Features section
- Quick Start includes concrete versioning example
- All documentation links working correctly
- New users immediately see the backward compatibility benefit

## Rationale

The `dsl_version` runtime filtering is PyKit's "killer feature" - it enables zero-downtime deployments with automatic backward compatibility. This should be prominently featured in the README, not hidden in detailed documentation. The Quick Start section now gives users an immediate "aha moment" showing how old applications can read new configs without errors.

===============================================================================================
# Documentation Update for DSL Version Runtime Filtering
**Date:** 2026-01-27 :: 12:15:00 (UTC: 2026-01-27 20:15:00)

Updated all documentation to properly explain the new `dsl_version` runtime filtering capabilities.

## Summary

All PyKit documentation has been updated to clearly explain how the `dsl_version` parameter enables true backward compatibility through runtime filtering of schema attributes. The updates emphasize the killer feature: old applications can automatically read new configuration files without errors.

## Files Modified

### 1. Documents/JSON_MODEL.md
- **Section "Runtime Version Control with `dsl_version`"** - Complete rewrite
  - Explains both JSON and programmatic ways to specify dsl_version
  - Documents the parse-time filtering mechanism
  - Provides comprehensive example showing v1/v2/v3 apps reading the same config
  - Added benefits table showing backward/forward compatibility scenarios

- **Section "Version Override Behavior"** - Enhanced
  - Clarifies difference between schema-time and runtime behavior
  - Shows how version overrides affect `__schema_version` metadata
  - Examples demonstrate runtime filtering with overridden keys

### 2. Documents/WHY_YOU_WANT_PYKIT.md
- **Section "Schema Versioning with Runtime Filtering"** - Rewritten
  - Highlights "The Killer Feature" - automatic compatibility
  - Real-world example: one config file, multiple app versions
  - Shows concrete behavior of v1/v2/v3 apps reading v3 config
  - Emphasizes "NO ERRORS, NO BREAKAGE" message

- **Comparison Table** - Updated
  - Added row: "Backward compatibility" - Automatic (dsl_version)
  - Changed: "Config versioning" to "Yes (runtime filtering)"

### 3. Source/pykit/skills/modelbase.md
- **Section "Schema Versioning"** - New subsection added
  - "Runtime Version Filtering with `dsl_version`"
  - Explains parse-time comparison mechanism
  - Practical examples showing v1/v2 apps reading v3 config
  - Emphasizes deployment benefit: one config, all environments

- **Section "Instantiation Modes"** - Enhanced
  - Added example with `dsl_version` parameter
  - Brief explanation of how parameter controls filtering

- **Section "Best Practices"** - Updated
  - Added practice #4: Use dsl_version for multi-version deployments
  - Added practice #8: Document schema version history
  - Added practice #10: Test with different dsl_version values
  - Renumbered existing practices

## Files Removed

### Documents/PYKIT_MODELBASE_SKILL.md
- **Redundant file removed**
- Was essentially identical to Source/pykit/skills/modelbase.md
- Only difference: arrow character (-> vs →)
- Single source of truth is now Source/pykit/skills/modelbase.md

## Documentation Philosophy

The updates emphasize:
1. **Practical benefits** - Show concrete examples, not just theory
2. **Real-world scenarios** - Deploy one config, multiple app versions
3. **No-breakage guarantee** - Old apps automatically ignore new keys
4. **Clear mechanism** - Explain the parse-time filtering logic
5. **Migration path** - Applications upgrade incrementally

## Key Messages Reinforced

- **Backward Compatibility**: Old applications can read new configuration files without modification
- **Forward Compatibility**: New applications can read old configuration files with defaults
- **Zero-Downtime Deployment**: Deploy new configs without coordinating app version upgrades
- **Runtime Filtering**: Parse-time checks prevent setting attributes from higher schema versions
- **Clean Separation**: Schema time (class definition) vs Runtime (instance creation)

===============================================================================================
# Comprehensive Testing for Schema Versioning DSL Runtime Filtering
**Date:** 2026-01-27 :: 11:45:00 (UTC: 2026-01-27 19:45:00)

Added comprehensive unit tests for the schema versioning system's runtime filtering capabilities, specifically testing the `dsl_version` parameter and associated metadata tracking features.

## Summary

Created a new test suite (`test_model_versioning_dsl.py`) with 22 tests that validate the runtime filtering system for schema versioning. This complements the existing `test_model_versioning.py` (14 tests) which validates schema definition aspects. The new tests focus on the NEW runtime capabilities introduced by the `dsl_version` parameter.

## Test Coverage Breakdown

### 1. Schema Version Tracking (3 tests)
- Verify `_{key}__schema_version` attributes are created for each schema key
- Validate version numbers are correctly stored
- Confirm `__set_{key}_lambda` tracking for auto-generated setters

### 2. User Override Protection (4 tests)
- Schema doesn't override user-defined attributes (protection at schema definition time)
- User-defined getters are preserved
- User-defined setters are preserved
- Complete user property override scenarios work correctly

### 3. Schema Version Override (4 tests)
- Higher version schemas override lower versions
- `__schema_version` attribute updates when overrides occur
- Pinned versions prevent processing later versions
- Type changes between versions work as expected

### 4. DSL Version Runtime Control (5 tests) - **PRIMARY NEW FEATURE**
- Default `dsl_version` (sys.maxsize) allows all schema versions
- Setting `dsl_version=1` filters out version 2+ keys at parse time
- `dsl_version=2` includes version 2 keys (equality check)
- JSON parsing respects `dsl_version` filtering
- Version overrides interact correctly with DSL filtering

### 5. Type Change Risks (3 tests)
- Document behavior when int becomes str across versions
- Document behavior when list becomes dict across versions
- Default value changes between versions (acceptable risk)

### 6. Integration Scenarios (3 tests)
- Full version evolution: v1 → v2 → v3 with overrides and filtering
- Mixed version keys with selective DSL filtering
- User-defined attributes interact correctly with versioning

## Files Created

1. **Test/test_model_versioning_dsl.py** (545 lines)
   - 22 comprehensive unit tests
   - Extensive documentation of expected behaviors
   - Documents acceptable risks (type changes between versions)
   - Validates runtime filtering mechanism

## Test Results

- **New tests**: 22 passed
- **All model tests**: 164 passed (142 existing + 22 new)
- **Full test suite**: 233 passed
- **No regressions**: All existing tests continue to pass

## Key Implementation Details Validated

1. **Schema Version Tracking** (model.py:267, 292)
   - `_{key}__schema_version` attribute stores the version number for each key
   - Used by `__parse_dom__()` to filter values based on `dsl_version`

2. **Lambda Setter Tracking** (model.py:287)
   - `__set_{key}_lambda` attribute tracks auto-generated setters
   - Allows version overrides to update setters appropriately

3. **User Override Protection** (model.py:265)
   - Checks if attribute exists WITHOUT `__schema_version` metadata
   - Preserves user-defined attributes, getters, and setters

4. **Runtime Filtering** (model.py:734-738)
   - `__parse_dom__()` checks `key_version > self._dsl_version`
   - Skips setting values for keys from higher schema versions
   - Enables backward compatibility at runtime

5. **DSL Version Initialization** (model.py:764)
   - Extracts `dsl_version` from kwargs, defaults to `sys.maxsize`
   - Stored as `self._dsl_version` instance attribute

## Architecture Insights

The versioning system has a clean separation:
- **Schema Definition Time**: `pinned` parameter controls which versions are processed
- **Runtime Filtering**: `dsl_version` parameter controls which values are set from JSON
- **User Protection**: Attributes without `__schema_version` are user-defined and protected

This dual-level control enables:
- Schema evolution (add new keys in higher versions)
- Backward compatibility (older apps ignore newer keys via `dsl_version`)
- User customization (developers can override schema behavior)

## Relationship to Existing Tests

- `test_model_versioning.py` - Tests schema DEFINITION system (pinned, overrides)
- `test_model_versioning_dsl.py` - Tests runtime FILTERING system (dsl_version parameter)
- Both test the same underlying implementation but different aspects
- Combined: 36 tests covering complete versioning system

===============================================================================================
# Enhanced Claude Code Integration with claude_init()
**Date:** 2026-01-27 :: 09:30:00 (UTC: 2026-01-27 17:30:00)

Added `pykit.claude_init()` convenience function for one-command Claude Code setup in consuming projects.

## Summary

PyKit now provides a simple, user-friendly initialization function that sets up everything needed for Claude Code integration. The new `claude_init()` function replaces the need to manually call `install_claude_skills()` and provides additional template files for project setup.

## Files Created

1. **Source/pykit/claude_templates/settings.local.json** - Template settings for Claude Code
   - Pre-configured permissions for common Python development tasks
   - Includes pytest, git, and python3 command permissions
   - Can be customized per-project

2. **Source/pykit/claude_templates/CLAUDE_SNIPPET.md** - Documentation snippet template
   - PyKit integration guide for CLAUDE.md files
   - Quick reference for ModelBase system
   - Links to full PyKit documentation

## Files Modified

1. **Source/pykit/skills/__init__.py**
   - Added `claude_init()` function (lines 144-253)
   - Added `shutil` import for file copying
   - Enhanced with template installation capabilities
   - Returns detailed result dictionary with installed file paths
   - Supports `include_settings` and `include_snippet` flags

2. **Source/pykit/__init__.py**
   - Added `claude_init` to `__all__` exports
   - Added import: `from .skills import claude_init`

3. **pyproject.toml**
   - Added package-data configuration for `pykit.claude_templates`
   - Ensures JSON and MD templates are included in distributions

4. **README.md**
   - Added "Claude Code Integration" section showing usage examples
   - Updated API Reference with `claude_init()` documentation

## Usage

### Simple Setup (Skills Only)
```python
import pykit
pykit.claude_init()
# Installs: .claude/skills/pykit/modelbase.md
```

### Full Setup (New Projects)
```python
import pykit
pykit.claude_init(include_settings=True, include_snippet=True)
# Installs:
#   .claude/skills/pykit/modelbase.md
#   .claude/settings.local.json
#   .claude/CLAUDE_SNIPPET.md
```

### Force Overwrite
```python
import pykit
pykit.claude_init(force=True, include_settings=True, include_snippet=True)
```

## Function Signature

```python
def claude_init(
    project_dir: Optional[Path] = None,
    force: bool = False,
    include_settings: bool = False,
    include_snippet: bool = False
) -> Dict[str, List[Path]]
```

## Benefits

- **One-Command Setup** - Replace manual installation steps with single function call
- **User-Friendly** - Short, memorable function name similar to `npm init` or `git init`
- **Flexible** - Optional templates for different use cases
- **Safe** - Won't overwrite existing files unless `force=True`
- **Discoverable** - Exported at top level: `pykit.claude_init()`
- **Informative** - Returns detailed result showing what was installed

## Backward Compatibility

✓ `install_claude_skills()` still available and unchanged
✓ `claude_skill()` still available and unchanged
✓ All existing code continues to work
✓ New function is purely additive

===============================================================================================
# Add Claude Code Skill for ModelBase System
**Date:** 2026-01-09 :: 14:30:00 (UTC: 2026-01-09 19:30:00)

Added a bundled Claude Code skill that teaches Claude how to create and maintain PyKit ModelBase-decorated classes.

## Summary

PyKit now includes a comprehensive skill document that can be loaded into Claude Code sessions to provide knowledge about the ModelBase/JSONMeta system. The skill is bundled with the package and accessible via `pykit.claude_skill()`.

## Files Created

1. **Source/pykit/skills/__init__.py** - Skills module providing:
   - `claude_skill()` - Returns the primary ModelBase skill content
   - `install_claude_skills()` - Install skills to a project's `.claude/skills/pykit/` directory
   - `get_skill(name)` - Get a specific skill by name
   - `list_skills()` - List all available skills

2. **Source/pykit/skills/modelbase.md** - Comprehensive skill document covering:
   - ALLOWED_JSON_KEYS structure and key definitions
   - Type specifications (primitives, collections, nested models, union types)
   - Schema versioning system
   - Include directives (JSON-level and schema-level)
   - Override operator usage
   - Generated methods (getters/setters)
   - Instantiation modes
   - JSON5 support
   - Complete examples
   - Exception handling
   - Best practices and common patterns
   - Debugging tips

3. **Documents/PYKIT_MODELBASE_SKILL.md** - Standalone copy of the skill for reference

## Files Modified

1. **Source/pykit/__init__.py**
   - Added `claude_skill` to `__all__` exports
   - Added import: `from .skills import claude_skill`

2. **pyproject.toml**
   - Added package-data configuration to include `*.md` files from `pykit.skills`

## Usage

```python
import pykit

# Install skills to current project's .claude/skills/pykit/ directory
pykit.install_claude_skills()

# Or install to a specific project
from pathlib import Path
pykit.install_claude_skills(Path('/path/to/project'))

# Force overwrite existing skills
pykit.install_claude_skills(force=True)
```

Programmatic access to skill content:

```python
import pykit

# Get the skill content as a string
skill_content = pykit.claude_skill()

# Or via the skills module
import pykit.skills
print(pykit.skills.list_skills())  # ['modelbase']
content = pykit.skills.get_skill('modelbase')
```

## Integration with Claude Code

The skill can be used in several ways:

1. **Automatic installation**: Run `pykit.install_claude_skills()` to install to `.claude/skills/pykit/`
2. **Programmatic access**: Use `pykit.claude_skill()` to get the content
3. **Reference documentation**: Read `Documents/PYKIT_MODELBASE_SKILL.md` directly

## Skill Content Highlights

The skill teaches Claude to:
- Understand the `ALLOWED_JSON_KEYS` schema structure
- Define typed attributes with appropriate `cls` and `valuecls` values
- Use schema versioning for backward-compatible evolution
- Implement include directives for modular configuration
- Use the override operator (`!`) for replacing vs merging
- Handle exceptions properly
- Follow best practices for ModelBase class design

## Testing

- Verified skill file is readable via `pykit.claude_skill()`
- Confirmed package-data configuration includes `.md` files
- All existing tests pass (202 tests)

===============================================================================================
# Refactor Include Directive Processing in Model System
**Date:** 2026-01-08 :: 10:45:00 (UTC: 2026-01-08 15:45:00)

Refactored the include directive processing system in `model.py` for clarity, maintainability, and single-source-of-truth naming.

## Changes

### 1. Added Class Constants to JSONMeta

Defined constants for include directive names and version-keyed storage:

```python
# Include directive names (used in ALLOWED_JSON_KEYS and JSON input)
INCLUDE = '__include__'
INCLUDE_ALL = '__include_all__'
INCLUDE_ONE = '__include_one__'
INCLUDE_SOME = '__include_some__'

# Version-keyed storage names (internal)
VERSION_INCLUDE = '__version_include'
VERSION_INCLUDE_ONE = '__version_include_one'
VERSION_INCLUDE_SOME = '__version_include_some'

# Routing map
_INCLUDE_ROUTING = {
    INCLUDE: VERSION_INCLUDE,
    INCLUDE_ALL: VERSION_INCLUDE,
    INCLUDE_ONE: VERSION_INCLUDE_ONE,
    INCLUDE_SOME: VERSION_INCLUDE_SOME,
}
```

### 2. Renamed Version-Keyed Storage

Changed internal storage names from confusing underscore patterns to clear names:
- `___include__` → `__version_include`
- `___include_one__` → `__version_include_one`
- `___include_some__` → `__version_include_some`

### 3. Improved Routing Logic in __process_attributes__

Replaced prefix-based key detection with explicit routing via `_INCLUDE_ROUTING`:

```python
# Before (confusing prefix check)
if key.startswith('_include_'):
    namespace[private_key][v].append(...)

# After (explicit routing)
if key in JSONMeta._INCLUDE_ROUTING:
    version_key = JSONMeta._INCLUDE_ROUTING[key]
    namespace[version_key][version].append(...)
```

### 4. Renamed Methods for Clarity

- `__process_inc_directives` → `__process_schema_include_directives`

### 5. Converted Match/Case to If/Elif

Converted `__parse_dom__` match block to if/elif to allow using class constants (Python match/case doesn't support constant comparison).

### 6. Added Comprehensive Docstrings

Added detailed docstrings to `__process_schema_include_directives` and `__parse_dom__` explaining:
- Two sources of include directives (schema vs JSON)
- Processing order
- Version-ordering of schema-level includes
- The re-processing prevention flag

### 7. Updated Documentation

Added "Include Processing Internals" section to `Documents/JSON_MODEL.md` with:
- Visual diagram of processing order
- Explanation of schema-level vs JSON-level includes
- Internal constants reference
- Recursive include processing details
- Debugging tips

## Impact

- All 202 unit tests pass
- No API changes - purely internal refactoring
- Clearer code for future maintenance
- Better documentation for users designing layered configurations

===============================================================================================
# Fix Logger Configuration for Multi-threaded Environments
**Date:** 2026-01-06 :: 21:29:08 (UTC: 2026-01-07 02:29:08)

Fixed `getLogger()` to properly configure each logger with handler and formatter on first access.

## Problem

After the circular import fix, `getLogger()` was simplified to just return the logger without configuring it. This broke multi-threaded environments where each thread's logger needs its own handler and formatter.

## Solution

### 1. Restore `_configured` Flag (DLog.__init__)

```python
def __init__(self, name: str) -> None:
    self._thread_logger = False
    self._configured = False  # Track configuration state
    ...
```

### 2. Configure Logger on First Access (getLogger)

```python
def getLogger(name: str, level: int = logging.NOTSET) -> logging.Logger:
    if logging.getLoggerClass() != DLog:
        logging.setLoggerClass(DLog)

    logger: DLog = logging.getLogger(name)

    # Configure if not yet configured
    # Use getattr for safety - Python's RootLogger doesn't have _configured
    if not getattr(logger, '_configured', False):
        config_level = level if level != logging.NOTSET else DEFAULT_LOG_LEVEL
        configLogger(logger, config_level)
        logger._configured = True

    return logger
```

### 3. Simplify setRootLogger()

```python
def setRootLogger(name: str = 'INIT', level: int = DEFAULT_LOG_LEVEL) -> logging.Logger:
    DLog.ROOT = None
    logger: DLog = getLogger(name, level)  # Delegates to getLogger
    DLog.ROOT = logger
    return logger
```

## Files Modified

1. **Source/pykit/logger.py**
   - Line 417: Added `self._configured = False` to `DLog.__init__`
   - Lines 286-299: Updated `getLogger()` to configure loggers on first access
   - Lines 324-327: Simplified `setRootLogger()` to delegate to `getLogger()`

## Testing

All 202 tests pass.

===============================================================================================
# Eliminate Circular Import in model.py
**Date:** 2026-01-06 :: 21:15:45 (UTC: 2026-01-07 02:15:45)

Eliminated circular import dependency between `model.py` and `pykit` package by using direct relative imports.

## Problem

When `import pykit` was executed, a circular import occurred:
1. `__init__.py` starts loading
2. `from .model import *` triggers model.py import
3. model.py line 76: `import pykit` re-enters the partially initialized package
4. `setRootLogger()` hadn't been called yet, causing potential logging issues

## Solution

### 1. Replace `import pykit` with Direct Imports (model.py)

**Before:**
```python
import pykit
from . import isEmpty
```

**After:**
```python
from .logger import getLogger
from .util import isEmpty, isNotEmpty
```

### 2. Update All Usage Sites (model.py)

| Line | Before | After |
|------|--------|-------|
| 299, 384 | `pykit.getLogger(LOG_TAG)` | `getLogger(LOG_TAG)` |
| 386 | `pykit.isNotEmpty(cname)` | `isNotEmpty(cname)` |
| 533 | `pykit.ModelBase.TEMPLATEDIR` | `ModelBase.TEMPLATEDIR` |

### 3. Move setRootLogger() Earlier (__init__.py)

Moved `setRootLogger()` call to immediately after `from .logger import *`, before any other imports that might need logging configured.

```python
from .logger import *

# NOTE: Initialize root logger BEFORE other imports that use pykit.
setRootLogger()

# Package metadata
...

from .model import *  # Now safe - logger already configured
```

## Files Modified

1. **Source/pykit/model.py**
   - Line 76-77: Changed imports from `import pykit` to direct relative imports
   - Lines 299, 384: `pykit.getLogger` → `getLogger`
   - Line 386: `pykit.isNotEmpty` → `isNotEmpty`
   - Line 533: `pykit.ModelBase.TEMPLATEDIR` → `ModelBase.TEMPLATEDIR`

2. **Source/pykit/__init__.py**
   - Lines 8-12: Added `setRootLogger()` call with explanatory comment
   - Removed outdated comment block about explicit initialization

## Impact

- **Circular import eliminated**: model.py no longer imports the pykit package
- **Cleaner architecture**: Direct imports make dependencies explicit
- **Early logger initialization**: Root logger configured before any module might need it
- **No API changes**: External usage remains unchanged

## Testing

All 202 tests pass:
```bash
$ pytest -v
============================= 202 passed in 0.29s ==============================
```

===============================================================================================
# Fix Include Directive Bugs and Add Comprehensive Test Suite
**Date:** 2026-01-06 :: 16:43:54 (UTC: 2026-01-06 21:43:54)

Fixed critical bugs in model.py include directive processing and created comprehensive test suite with 202 tests covering all PyKit modules.

## Summary

The include directives (`__include__`, `__include_one__`, `__include_some__`) had multiple bugs preventing correct operation. All bugs have been fixed and verified with a new comprehensive test suite.

## Bugs Fixed in model.py

### 1. Match Statement Pattern Bug (lines 605-608)
**Problem:** Used tuple syntax instead of OR pattern in Python match statement
```python
# Before (broken - creates tuple, never matches)
match private_key:
    case ('__include__', '__include_all__'):

# After (fixed - proper OR pattern)
match k:
    case '__include__' | '__include_all__':
```

### 2. Private Key Transformation Bug (line 605)
**Problem:** Matched against `private_key` (prefixed with `_`) instead of original key `k`
- `private_key = f"_{k}"` meant `__include__` became `___include__`
- Match cases never matched because they checked for `__include__` not `___include__`

### 3. Path Concatenation Bug (line 529)
**Problem:** String concatenation without path separator
```python
# Before (broken - creates "templates/foo" + "file.json5" = "templates/foofile.json5")
incfile = str(pykit.ModelBase.TEMPLATEDIR) + incfile[1:]

# After (fixed - proper path joining)
incfile = str(pathlib.Path(pykit.ModelBase.TEMPLATEDIR) / incfile[1:])
```

### 4. `__include_one__` Not Stopping at First File (lines 534-541)
**Problem:** `break` only exited inner loop; outer loop continued processing remaining files
```python
# Before (broken - break only exits inner loop)
if not all and one:
    break

# After (fixed - return exits completely)
if not all and one:
    return
```

### 5. `__include_some__` Raising Errors for Missing Files (lines 546-555)
**Problem:** Raised exception when no files found, but `__include_some__` should silently skip missing files
```python
# Before (broken - always raised if not found_some)
if not found_some:
    raise ModelException(...)

# After (fixed - only raise for __include_one__)
if one and not found_some:
    raise ModelException(...)
# __include_some__: no error even if no files found
```

### 6. Attribute Access Bug in `__process_inc_directives` (lines 573-579)
**Problem:** Used wrong attribute names (missing underscore prefix)
```python
# Before (broken)
if (incs := getattr(self, '__include__', None)) and incs:

# After (fixed - includes leading underscore)
if (incs := getattr(self, '___include__', None)) and incs:
```

## Test Suite Created

Created comprehensive test suite with **202 tests** across 14 test files:

### Test Files Created
| File | Tests | Coverage |
|------|-------|----------|
| `conftest.py` | - | Shared fixtures and helpers |
| `test_model_core.py` | 19 | JSONMeta metaclass, ModelBase instantiation |
| `test_model_types.py` | 24 | Primitive, list, dict, custom class types |
| `test_model_includes.py` | 17 | All include directive variants |
| `test_model_override.py` | 8 | Override operator and merge behavior |
| `test_model_versioning.py` | 14 | Version system and pinning |
| `test_model_integration.py` | 11 | Real .json5 file I/O |
| `test_model_errors.py` | 12 | Exception handling |
| `test_exceptions.py` | 18 | Exception hierarchy |
| `test_logger.py` | 12 | Logging system |
| `test_util.py` | 17 | Utility functions |
| `test_filehash.py` | 7 | File hashing |
| `test_thread.py` | 7 | Thread utilities |
| `test_stub_generator.py` | 6 | Stub generation |

### Key Test Fixtures (conftest.py)
- `create_test_model()` - Dynamic ModelBase subclass creation
- `temp_json_file` - Factory for temporary .json5 files
- `model_temp_dir` - Configures TEMPLATEDIR for include testing
- `simple_model_class` / `collection_model_class` - Pre-configured models

## Files Modified

1. **Source/pykit/model.py**
   - Lines 510-555: Rewrote `__load_include_list()` with correct logic
   - Lines 573-579: Fixed attribute names in `__process_inc_directives()`
   - Lines 605-608: Fixed match statement pattern

## Files Created

- `Test/conftest.py` - Shared test infrastructure
- `Test/test_model_core.py` - Core metaclass tests
- `Test/test_model_types.py` - Type system tests
- `Test/test_model_includes.py` - Include directive tests
- `Test/test_model_override.py` - Override tests
- `Test/test_model_versioning.py` - Versioning tests
- `Test/test_model_integration.py` - Integration tests
- `Test/test_model_errors.py` - Error handling tests
- `Test/test_exceptions.py` - Exception tests
- `Test/test_logger.py` - Logger tests
- `Test/test_util.py` - Utility tests
- `Test/test_filehash.py` - Filehash tests
- `Test/test_thread.py` - Thread tests
- `Test/test_stub_generator.py` - Stub generator tests

## Testing

```bash
$ python3 -m pytest Test/ -v
============================= 202 passed in 0.29s =============================
```

All 202 tests pass successfully.

## Impact

1. **Include Directives Now Work**: All three variants (`__include__`, `__include_one__`, `__include_some__`) function correctly
2. **Comprehensive Coverage**: 202 tests covering model.py and all other PyKit modules
3. **Regression Prevention**: Test suite prevents future regressions in critical functionality
4. **Documentation**: Tests serve as executable documentation of expected behavior

===============================================================================================
# IDE Support for Dynamic Model Attributes - Implementation Summary
**Date:** 2026-01-05 :: 19:45:00 (UTC: 2026-01-05 22:45:00)

Added comprehensive IDE support for PyKit's metaclass-based JSON model system. IDEs and type checkers can now see, autocomplete, and type-check dynamically-created model attributes.

## Changes Made

### 1. Enhanced ModelBase with Runtime Attribute Discovery

**File**: `Source/pykit/model.py`

**Changes**:
- Added `__getattr__` method (lines 685-710) to enable runtime attribute access for IDE discovery
- Added `__dir__` method (lines 712-734) to expose all available attributes and methods to IDEs

**Benefits**:
- IDEs can now discover available attributes through `dir()` inspection
- Better error messages when accessing non-existent attributes
- Works with IDEs that support dynamic attribute discovery (VSCode, PyCharm, etc.)

### 2. Created Stub File Generator

**File**: `Source/pykit/stub_generator.py` (new)

**Functionality**:
- Analyzes Python files using AST (Abstract Syntax Tree)
- Extracts `ALLOWED_JSON_KEYS` definitions from model classes
- Generates corresponding `.pyi` stub files with full type information
- Supports batch generation across entire directories

**Features**:
- Parses all field specifications including types and defaults
- Generates proper type annotations (e.g., `list[str]`, `dict[str, int]`)
- Creates getter and setter method stubs
- Can be run manually or integrated into build process

**Usage**:
```bash
# Generate stub for single model
python3 -m pykit.stub_generator --file Source/pykit/models.py --model MyModel

# Generate stubs for all models in a directory
python3 -m pykit.stub_generator --scan Source/pykit
```

### 3. Created Comprehensive Documentation

**File**: `Documents/IDE_SUPPORT.md` (new)

**Contents**:
- Problem explanation and solutions
- Step-by-step instructions for using both runtime discovery and stub files
- IDE configuration guides (VSCode, PyCharm)
- Type checker setup (mypy, pyright)
- Integration with build systems
- Best practices and troubleshooting

## How It Works

### Before (Problem)
```python
tool = Tool(config='config.json')
tool.toolid  # IDE: AttributeError - 'Tool' has no attribute 'toolid'
tool.get_toolid()  # IDE: No autocomplete available
```

### After (Solution 1 - Runtime Discovery)
```python
tool = Tool(config='config.json')
dir(tool)  # IDE can now see all attributes and methods
tool.toolid  # IDE provides autocomplete
tool.get_toolid()  # IDE can suggest this method
```

### After (Solution 2 - Stub Files)
Generate a `.pyi` stub file next to your model file. Now:
```python
tool: Tool = Tool(config='config.json')  # Full type checking
tool.toolid  # IDE shows: toolid: str (from stub file)
tool.get_toolid()  # IDE knows return type is str | None
tool.set_toolid(value)  # IDE validates parameter type
```

## Architecture

### `__getattr__` Implementation
- Intercepts attribute access for dynamically-created attributes
- Returns private attribute values or getter methods
- Provides clear error messages for missing attributes
- Enables IDE attribute discovery

### `__dir__` Implementation
- Enumerates all attributes created by the metaclass
- Includes both public names and getter/setter methods
- Returns sorted list for consistent IDE presentation
- Works with IDE autocomplete and `dir()` introspection

### Stub Generator Architecture
- **AST Analysis**: Parses Python files to find model classes
- **Key Extraction**: Analyzes `ALLOWED_JSON_KEYS` structure
- **Type Mapping**: Converts class type strings to Python type annotations
- **Code Generation**: Creates valid `.pyi` stub file content
- **File I/O**: Writes stub files alongside source files

## Benefits

- **Developer Experience**: Full autocomplete and type checking in IDEs
- **Code Quality**: Type checkers (mypy, pyright) can validate model usage
- **Reduced Errors**: IDE warnings catch type mistakes before runtime
- **Self-Documenting**: Stub files serve as documentation of model structure
- **Backward Compatible**: No changes to existing code, purely additive

===============================================================================================
# PyKit as Bif Dependency: Automatic IDE Stub Generation Support (EXPERIMENTAL)
**Date:** 2026-01-05 :: 19:45:00 (UTC: 2026-01-05 22:45:00)

> **Note**: This feature is experimental and not officially supported. Standard PyKit installation is via pip.

Prepared PyKit as a reusable Bif library that consuming projects can integrate via version set dependencies. Implemented automatic stub generation for IDE support with zero configuration.

## Summary

PyKit can now be added to Bif projects via `bif add vs-pykit-Live@tip`. Consuming projects automatically get:
- ModelBase system for JSON configuration parsing
- IDE autocomplete and type checking (PyCharm, VSCode, mypy, pyright)
- Automatic `.pyi` stub generation in `Build/.ide/stubs/`
- No configuration needed - stubs regenerate with every build

## Files Created

1. **Config/imap-pykit.yml** - Bif build recipes for stub generation
   - Defines `#GenerateModelStubs` virtual target
   - Consuming projects include this file in their imap.yml
   - Automatically scans source for ModelBase classes and generates stubs

2. **Config/vs/Live/pykit-tip.js5** - Version set definition
   - Registers PyKit as vs-pykit-Live@tip dependency
   - Exports imap.yml, source code, and stub generator
   - Enables `bif add vs-pykit-Live@tip` workflow

3. **Documents/DEPENDENCY_USAGE.md** - Complete integration guide
   - Step-by-step setup instructions for consuming projects
   - IDE configuration examples (VSCode, PyCharm, mypy)
   - Usage patterns and troubleshooting guide
   - Example project structure and workflow

4. **stub_generator.py** - Enhanced with --output-dir support
   - New `--output-dir` flag to generate stubs in separate directory
   - Preserves source directory structure in output
   - Example: `Source/myapp/models.py` → `Build/.ide/stubs/myapp/models.pyi`

## Files Modified

1. **Source/pykit/stub_generator.py** (lines 288-321)
   - Added `--output-dir` argument to argparse
   - Modified scan loop to preserve relative directory paths
   - Creates output directory structure with parent directories
   - Maintains backward compatibility - original behavior unchanged when --output-dir not specified

2. **CLAUDE.md**
   - Added "Using PyKit as a Dependency" section
   - Documented quick integration steps
   - Links to detailed setup and IDE support docs

## Architecture

### Consuming Project Workflow

```
1. bif add vs-pykit-Live@tip
   └─> Updates Config/vs/bif/tip.js5: needs = ['vs-pykit-Live@tip']

2. Edit imap.yml:
   ├─> Set PYKIT_ROOT = '/Volumes/Development/DV/Live/PyKit'
   ├─> Include '{PYKIT_ROOT}/Config/imap-pykit.yml'
   └─> Add '#GenerateModelStubs' to Python bundle needs

3. bif do 3  (Build)
   └─> Runs #GenerateModelStubs target
      ├─> Scans Source/**/*.py
      ├─> Finds ModelBase classes with ALLOWED_JSON_KEYS
      └─> Generates .pyi to Build/.ide/stubs/

4. IDE autocomplete works! PyCharm/VSCode find stubs automatically
```

### Version Set Integration

- PyKit registers in `Config/vs/Live/pykit-tip.js5`
- Consuming projects update `Config/vs/bif/tip.js5` with `needs: ['vs-pykit-Live@tip']`
- Version set exports PyKit location and resources
- Consuming projects reference via `${PYKIT_ROOT}` in imap.yml

### Build Recipe Design

`#GenerateModelStubs` virtual target:
- **Inputs**: All .py files in consuming project's source (glob tracked by Bif)
- **Outputs**: .pyi files in `Build/.ide/stubs/`
- **Behavior**: Runs only when source files change (Bif dependency tracking)
- **Tool**: `python3 -m pykit.stub_generator`
- **Integration**: Consuming projects add to Python bundle needs

## Key Features

### Zero Configuration
- Automatically discovers all ModelBase classes in consuming project
- No manual file listing or configuration needed
- Stubs regenerate with every build

### IDE Support
- **VSCode**: Add `Build/.ide/stubs` to python.analysis.extraPaths
- **PyCharm**: Add `Build/.ide/stubs` to interpreter paths
- **mypy/pyright**: Add to mypy_path or typeshedPath
- Full autocomplete, type checking, and go-to-definition support

### Backward Compatible
- No changes to PyKit's public API
- Existing PyKit usage unaffected
- Stub generation is optional - consuming projects can skip `#GenerateModelStubs` if not needed

### Follows Bif Conventions
- Uses version set system for dependencies
- Implements virtual targets for build recipes
- Follows environment variable patterns
- Uses glob patterns for dependency tracking

## Testing

### Unit Tests
- ✓ stub_generator.py --output-dir preserves directory structure
- ✓ Created test model with ALLOWED_JSON_KEYS
- ✓ Generated stub file matches expected format
- ✓ Relative paths computed correctly

### Integration Verification
- ✓ Config/imap-pykit.yml follows Bif YAML conventions
- ✓ Version set definition valid JS5
- ✓ PYTHONPATH configuration works
- ✓ Documentation complete and accurate

## Documentation

- **DEPENDENCY_USAGE.md**: 400+ lines covering installation, configuration, usage examples, troubleshooting
- **CLAUDE.md**: Added dependency section with quick start
- **imap-pykit.yml**: Extensive comments explaining build recipe design
- **pykit-tip.js5**: Annotated version set definition

## Benefits for Consuming Projects

1. **IDE Productivity**: Full autocomplete, type hints, and error detection
2. **Type Safety**: Works with mypy and pyright for static type checking
3. **Zero Maintenance**: Stubs auto-regenerate - no manual updates
4. **Clean Architecture**: Stubs in Build/ keep source directory clean
5. **Team Alignment**: Everyone gets same IDE configuration
6. **Build Integration**: Stubs ready immediately after build completes

## Future Enhancements

- Auto-detect PYKIT_ROOT from version set exports
- Caching for faster builds on large projects
- PyPI package distribution for non-Bif users
- IDE plugins for one-click setup

## Backward Compatibility

✓ All changes are additive - no breaking changes
✓ PyKit can still be used standalone without version sets
✓ Existing code using PyKit continues to work unchanged
✓ Stub generation is optional feature

===============================================================================================
## Critical Bug Fixes: Thread Safety, Resource Leaks, and Error Handling
**Date:** 2026-01-05 :: 17:45:00 (UTC: 2026-01-05 22:45:00)

Fixed critical thread-safety race conditions, resource management leaks, and error handling issues discovered during code analysis of core PyKit utilities.

### Changes Made

**Thread Safety Fixes:**
- **Source/pykit/thread.py (Lines 8-37)**: Created `ThreadSafeDict` class - thread-safe dictionary wrapper using locks for all operations (__getitem__, __setitem__, __delitem__, __contains__, get, pop) to replace standard dict in ThreadIdLogStream. Fixes critical race condition where check-then-act on self.logs could corrupt data in multi-threaded environments.
- **Source/pykit/logger.py (Lines 58-86)**: Created `_ThreadSafeList` class - thread-safe list wrapper using locks for append, pop, insert, __len__, and __bool__ operations. Converts global LEVEL_STACK (line 86) to thread-safe implementation preventing log level corruption in concurrent threads using pushLevel/popLevel.

**Resource Management Fixes:**
- **Source/pykit/util.py (Lines 118-123)**: Fixed `unzipFile()` resource leak - replaced manual zip.open()/extractall()/close() pattern with context manager (`with zipfile.ZipFile(...) as zip`). Guarantees file handle closure even if extractall() raises exception.
- **Source/pykit/filehash.py (Lines 86-95)**: Fixed seek error crash on small files in `compute_sparse_file_digest()` - added bounds checking before seeking backward. Now checks if file_size >= BLOCK_SIZE before attempting seek(-BLOCK_SIZE, SEEK_END), preventing seek before file start on files 4097-4224 bytes. Readinto and digest.update moved outside nested if to handle all file sizes correctly.

**Error Handling Improvements:**
- **Source/pykit/util.py (Lines 100-109)**: Enhanced `copyFileWithReplace()` - changed silent return to raise MissingResourceError when source missing; wrapped read_text/write_text in try-except IOError handling.
- **Source/pykit/util.py (Lines 112-116)**: Enhanced `writeDataToFile()` - added try-except IOError handling with meaningful error messages on write failures.
- **Source/pykit/util.py (Lines 125-144)**: Hardened `moveFiles()` - added type hints (pathlib.Path | str), validation that both directories exist and are directories (not files), converted to pathlib for consistency, added IOError exception handling. Prevents silent failures and invalid overwrites.
- **Source/pykit/util.py (Lines 137-141)**: Fixed `getModule()` exception handling - changed from catching TypeError to correctly catching (ImportError, ModuleNotFoundError, AttributeError). TypeError was never raised by importlib.import_module; now correctly handles actual import failures.

**Initialization Refactoring:**
- **Source/pykit/__init__.py (Lines 22-28)**: Removed automatic `setRootLogger()` call at module import time. Added documentation explaining this should be called explicitly by applications, preventing unexpected side effects and circular import risks. Applications must now call `pykit.setRootLogger('AppName')` once at startup if needed.
- **Source/pykit/logger.py (Lines 199-214)**: Refactored logger initialization - moved logger class setup from `getLogger()` to `setRootLogger()`. Previously, every getLogger() call would set logging.setLoggerClass(DLog), causing repeated global state mutation. Now happens once in setRootLogger() as intended.

### Impact

1. **Critical Fixes**: Eliminated thread-safety race conditions that could corrupt data in multi-threaded logging (severity: HIGH)
2. **Resource Safety**: Fixed file descriptor leaks and seek errors preventing crashes on edge case file sizes (severity: HIGH)
3. **Error Visibility**: Functions now raise exceptions instead of silently failing, improving debuggability (severity: MEDIUM)
4. **API Consistency**: Standardized to pathlib.Path, consistent error handling patterns, and proper validation (severity: MEDIUM)
5. **Cleaner Initialization**: Removed implicit side effects from module imports, enabling better control over application startup (severity: MEDIUM)

### Testing

- ✓ Import validation: pykit package imports successfully with all fixes
- ✓ ThreadSafeDict: Verified lock-based thread safety implementation
- ✓ unzipFile: Confirmed context manager usage
- ✓ moveFiles: Validated error handling and directory validation
- ✓ getModule: Confirmed correct exception types caught
- ✓ LEVEL_STACK: Verified _ThreadSafeList is thread-safe
- ✓ No import-time side effects: Verified setRootLogger() no longer called automatically

### Notes for Users

Applications relying on automatic logger initialization should be updated:
```python
# OLD (still works but setRootLogger no longer automatic)
import pykit
logger = pykit.getLogger('myapp')

# NEW (recommended - explicit initialization)
import pykit
pykit.setRootLogger('myapp')  # Call once at startup
logger = pykit.getLogger('myapp')
```

===============================================================================================
## Code Quality Improvements in model.py
**Date:** 2026-01-05

Enhanced code quality and maintainability through refactoring, optimization, type hints, and comprehensive documentation.

### Changes Made

**Code Refactoring:**
- Line 273: Fixed non-Pythonic code - changed `ModelBase.MODULE_CACHE.__contains__(module)` to `module in ModelBase.MODULE_CACHE`
- Line 333: Standardized naming convention - renamed parameter `ismeta` to `is_meta` for PEP 8 compliance
- Line 373: Improved error message to include actual type information - `Value {value} (type: {type(value).__name__})`
- Lines 539-546: Optimized `__repr__` method - replaced inefficient string concatenation loop with list comprehension and join

**Type Hints Added:**
- Added `typing` imports: `Any, Dict, List, Optional, Union`
- Added return type hints to public API methods:
  - `__init__(...) -> None`
  - `__repr__() -> str`
  - `reset_include_processed() -> None`
  - `isinstance_annotated(val: Any, annotation: str) -> bool`
- Added type hints to internal methods: `__loadJSON__`, `__locateModule__`, `__locateClass__`, `__get_instance__`

**Comprehensive Docstrings Added:**
- All exception classes: `ModelException`, `InvalidJSONException`
- Metaclass: `JSONMeta` with usage examples
- Base class: `ModelBase` with feature description
- Public methods: `__init__`, `__repr__`, `reset_include_processed`, `isinstance_annotated`
- Internal methods: `__loadJSON__`, `__locateModule__`, `__locateClass__`, `__get_instance__`
- Wrapper classes: `ModelDict`, `ModelList`
- All docstrings follow Google-style format with Args, Returns, Raises, and Examples sections

### Impact

These improvements provide:
1. **Better Performance**: Optimized `__repr__` uses O(n) time instead of O(n²) for string building
2. **Improved IDE Support**: Type hints enable better autocomplete, error detection, and refactoring assistance
3. **Self-Documented Code**: Comprehensive docstrings enable help() function and improve IDE tooltips
4. **Python Best Practices**: PEP 8 compliance with standard naming conventions and Pythonic code patterns

### Testing
- All changes validated: code imports without errors
- No breaking changes to public API
- All type hints are compatible with Python 3.10+

===============================================================================================
## Fix Critical Bugs in model.py
**Date:** 2026-01-05

Fixed three critical bugs identified during code review of Source/pykit/model.py.

### Changes Made

- **Line 392**: Changed `error_msgs = None` to `error_msgs = ""` to prevent runtime crash on string concatenation (line 412)
- **Line 412**: Fixed incomplete f-string from `error_msgs += '{incfile}: {e}\n'` to `error_msgs += f'{incfile}: {e}\n'`
- **Line 19** (documentation): Added missing comma after `'Logger',}` to `'Logger',},` in ALLOWED_JSON_KEYS example
- **Line 58** (documentation): Fixed method call from `tool.get_silent` to `tool.get_silent()` with parentheses

### Impact

These fixes prevent:
1. Runtime TypeError when `__include_some__` fails to load files and attempts error message concatenation
2. Silent string formatting bugs in error reporting
3. Invalid Python syntax in code documentation examples

===============================================================================================
## Create CLAUDE.md with Project Guidance
**Date:** 2026-01-05

Created a comprehensive CLAUDE.md file in the project root to guide future Claude Code instances working with the PyKit codebase.

### Changes Made

- **Created:** `/CLAUDE.md` - Comprehensive project documentation including:
  - Project overview explaining PyKit as a Bif-managed Python utility library
  - Complete project structure mapping following Bif standards
  - Detailed documentation of 6 core modules (model, repo, logger, util, filehash, thread, exceptions)
  - Build and development commands with practical examples
  - Deep architectural notes on three key subsystems:
    - JSON-to-class conversion using JSONMeta metaclass
    - Thread-aware logging system initialization
    - GitPython-based repository abstraction
  - Build configuration details for imap.yml and bif.js5
  - Common development workflow
  - Key dependencies and extensibility points

### Rationale

The CLAUDE.md provides:
- Quick onboarding for future development work on PyKit
- Reference for Bif build system commands and target options
- Architecture insights needed to understand multi-module interactions
- Practical commands for testing, building, and local development
- Context on Python flavor compilation with Nuitka and C/Clang flavor support
