# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**PyKit** is a Bif-managed Python utility library providing foundational capabilities for building robust Python applications. It uses a metaclass-based JSON configuration system, advanced logging with thread tracking, and abstractions for repository management and file operations.

The project is built with the **Bif build system** and supports multiple flavors (Python and Gcc) with configurations for both development and production builds.

## Project Structure

Following the Bif project tree standard:
- **Source/pykit/** - Core Python package with utilities, logging, model system, repository abstractions, and file operations
- **Source/python/** - Python-specific source files
- **Test/** - Test suite configuration (pytest-based)
- **Build/** - Temporary build artifacts (can be safely deleted)
- **Artifacts/** - Final build outputs
- **Config/** - Bif configuration files, plugins, and version settings
- **Documents/** - Project documentation and changelog

## Key Modules

- **model.py** - JSONMeta metaclass and ModelBase for JSON-to-Python-class conversion with typed attribute support
- **repo.py** - BRepo class wrapping GitPython for git repository abstraction
- **logger.py** - Enhanced logging with thread ID tracking and log level control
- **util.py** - General utility functions (file operations, type conversions, directory management)
- **filehash.py** - FastFileHash implementation for efficient file hashing
- **thread.py** - Thread management utilities including ThreadIdLogStream
- **exceptions.py** - Custom exception hierarchy (PyKitError, ModelException, etc.)

## Build and Development Commands

### Build System (Bif)

Bif is the primary build system. Key commands:

```bash
# List all available top-level build targets
bif do -l

# Build specific targets (use numbers from the list above)
bif do <n>/<m>/...

# Examples:
# Build Python Release bundle
bif do 3

# Build Python Debug bundle for testing
bif do 4

# Build C/Clang bundles (platform-specific)
bif do 1  # Windows Release
bif do 2  # Darwin Release with Gcc
```

For detailed help:
```bash
bif -h
bif <command> -h
```

### Testing

Run tests using the configured test bundle:

```bash
# Run all tests
bif do 4  # Builds and runs Python Test bundle

# Run tests directly with pytest (after Source is accessible)
pytest

# Run specific test file
pytest Test/<path_to_test_file>

# Run with verbose output
pytest -vv
```

Test configuration is in `Test/pytest.ini` which sets pythonpath to `Source`.

### Python Development

The project can be used as a Python library:

```bash
# Add Source to PYTHONPATH for direct use
export PYTHONPATH="${PYTHONPATH}:/Volumes/Development/DV/Live/PyKit/Source"

# Import and use
python3 -c "import pykit; logger = pykit.getLogger('myapp')"
```

### Building Artifacts

Build wheel and source distributions with artifacts placed in the `Artifacts/` directory:

```bash
# Build distributions (wheel + sdist) to Artifacts/
python3 -m build --outdir Artifacts

# The command produces:
# - Artifacts/pykit-1.0.0-py3-none-any.whl (wheel distribution)
# - Artifacts/pykit-1.0.0.tar.gz (source distribution)
```

**Build Configuration:**
- Intermediate build artifacts go to `Build/` (configured in setup.py)
- Final distributions go to `Artifacts/` (via --outdir flag)
- Source package is in `Source/`

## Architecture Notes

### JSON-to-Class Conversion System (model.py)

PyKit uses a sophisticated metaclass system for converting JSON configurations to Python class instances. Key concepts:

- **JSONMeta metaclass** - Processes ALLOWED_JSON_KEYS to define expected JSON structure
- **ModelBase** - Base class providing JSON parsing capabilities
- **Versioned schemas** - ALLOWED_JSON_KEYS supports versioning through numbered entries

Typical usage pattern:
1. Define ALLOWED_JSON_KEYS with modules to search, version, and key specifications
2. Specify key name, class type, valuecls (for collections), and optional defaults
3. Instantiate with JSON input: `MyClass(config='path.json')` or `MyClass(json=json_string)`
4. Access typed attributes directly on the instance

### Logging System (logger.py)

- **Thread-aware logging** - ThreadIdLogStream tracks thread IDs in log output
- **Root logger initialization** - `setRootLogger()` is called in `__init__.py` for package-wide logging
- **Log level mapping** - `mapDefaultLogLevel()` provides consistent level handling
- **Utility functions** - `isDebug()`, `VOMIT()`, `NOTICE()`, `HERE()`, `CALLER()` for quick logging

### Repository Abstraction (repo.py)

- **BRepo class** - Wraps GitPython Repo with BADU standard naming conventions
- **Git operations** - Supports init, clone, and standard git operations
- **Path handling** - Works with pathlib for robust path operations

## Important Build Configuration Details

### imap.yml Structure

Defines how targets are built:
- Python flavor uses **Nuitka** for standalone executable compilation (`--onefile --standalone`)
- Clang flavor compiles C code with gcc, uses tar/gzip wrapping for distribution
- Test bundles run pytest on the Python artifacts
- Build outputs go to `Build/` directory, final artifacts to `Artifacts/` directory

### bif.js5 Configuration

- Platform-specific bundle definitions (Windows, Darwin)
- Flavor support for Python and Gcc
- Debug and Release build configurations
- Package name: 'PyKit'
- Deployment configurations defined but not yet implemented

## Common Development Workflow

1. **Make code changes** - Edit files in `Source/pykit/`
2. **Run tests** - `bif do 4` or direct `pytest`
3. **Build for development** - `bif do 3` (Python Release)
4. **Debug** - Use pytest with specific test files and `-vv` flags
5. **Document changes** - Update `Documents/CHANGELOG.md` per the plan in global CLAUDE.md

## Key Dependencies

- GitPython - Git repository operations
- Nuitka - Python to executable compilation
- pytest - Testing framework
- Python 3.x

## Using PyKit as a Dependency

> **⚠️ EXPERIMENTAL - NOT OFFICIALLY SUPPORTED**
>
> Bif build system integration for using PyKit as a dependency is experimental and not officially supported at this time.
> The standard installation method for PyKit is via pip (see main README.md).

PyKit can be integrated into other Bif-managed projects as a version set dependency (experimental). This provides:

- **ModelBase system** for JSON configuration parsing with automatic typed class generation
- **Automatic IDE stub generation** for autocomplete and type checking (PyCharm, VSCode, mypy, pyright)
- **Logger utilities** with thread tracking and configurable log levels
- **Repository abstractions** for git operations
- **File operation utilities** including hashing and directory management

### Quick Integration

```bash
# Add PyKit to your project
bif add vs-pykit-Live@tip

# Edit your project's imap.yml to include PyKit build recipes
# See Documents/USING_PYKIT_AS_BIF_DEPENDENCY.md for complete instructions
```

### Benefits

- **Zero-configuration model discovery** - Automatically finds and generates stubs for all ModelBase classes
- **Automatic stub regeneration** - Stubs in `Build/.ide/stubs/` regenerate with every build
- **IDE-ready** - Full autocomplete and type checking without manual setup
- **Follows Bif conventions** - Uses version sets, virtual targets, and standard patterns

### Documentation

For complete setup instructions, see [Documents/DEPENDENCY_USAGE.md](Documents/USING_PYKIT_AS_BIF_DEPENDENCY.md).

For IDE support details, see [Documents/IDE_SUPPORT.md](Documents/IDE_SUPPORT.md).

## Notes for Future Development

- The project is structured to support multiple language flavors (currently Python and C/Clang)
- Model system is extensible for new JSON-based configuration types
- Logging system is designed for concurrent/threaded applications
- Repository abstraction enables potential future multi-repo support
