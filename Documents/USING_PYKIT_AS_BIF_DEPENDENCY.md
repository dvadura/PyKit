# Using PyKit as a Bif Dependency

> **⚠️ EXPERIMENTAL - NOT OFFICIALLY SUPPORTED**
>
> Bif build system integration is experimental and not officially supported at this time.
> This documentation is provided for development and testing purposes only.
> The standard installation method for PyKit is via pip (see main [README.md](../README.md)).

PyKit can be integrated into Bif-managed projects as a version set dependency. This guide walks through the complete setup process for experimental/development use.

## Overview

When you add PyKit as a dependency, your project gains:

- **ModelBase System** - JSON configuration parsing with automatic class generation
- **Automatic Stub Generation** - IDE autocomplete and type checking for your model classes
- **Logger Utilities** - Advanced logging with thread tracking and log levels
- **Repository Abstractions** - Git repository wrapper (BRepo)
- **File Operations** - Utilities for file hashing, directory management

## Installation

### Step 1: Add PyKit to Your Project

Run the Bif command to add PyKit as a version set dependency:

```bash
cd /path/to/your/project
bif add vs-pykit-Live@tip
```

This updates your `Config/vs/bif/tip.js5`:

```js5
{
   pkgname: 'YourProject',
   needs: [
       'vs-pykit-Live@tip',  // ← Added by bif add
   ]
}
```

### Step 2: Configure Your Build

Edit your project's `imap.yml` to include PyKit's build recipes and set up stub generation.

Add to the top of `imap.yml`:

```yaml
# ==============================================================================================
# PyKit Dependency Configuration
# ==============================================================================================

env:
  # PyKit installation root (adjust path if PyKit is elsewhere)
  PYKIT_ROOT: '/Volumes/Development/DV/Live/PyKit'

  # Python path for runtime imports
  PYTHONPATH: '{PYTHONPATH}:{PYKIT_ROOT}/Source'

# Include PyKit's build recipes
__include__:
  - '{PYKIT_ROOT}/Config/imap-pykit.yml'
```

Then, find your Python bundle definition and add `#GenerateModelStubs` to its needs:

```yaml
# Example Python bundle (adjust target name to match your project)
'{BIF_ART_PACKAGE_BASE}+py,{BIF_ART_PACKAGE_VERSION}-{BIF_BUILD_HOST_PLATFORM}._._-_.bin':
  needs:
    - '#GenerateModelStubs'  # ← Add this line for auto stub generation
    - '{BIF_ART_PACKAGE_BASE}+py-{BIF_BUILD_HOST_PLATFORM}.{1}-{3}.bin'
    # ... other dependencies

  env:
    PYTHONPATH: '{PYTHONPATH}:{PYKIT_ROOT}/Source'

  try:
    - idir: '{BIF_BIN_BUILDDIR}'
      bdir: '{BIF_PRJ_SOURCEDIR}'
      tool: nuitka
      options:
        - '--onefile'
        - '--standalone'
        - '--no-progressbar'
      args:
        - '--output-file={BIF_ART_OUTPUT}'
        - '__main__.py'
```

### Step 3: Set Environment Variables

Ensure PyKit's source is on your PYTHONPATH. Add to your shell configuration (`~/.bashrc`, `~/.zshrc`, etc.):

```bash
export PYTHONPATH="${PYTHONPATH}:/Volumes/Development/DV/Live/PyKit/Source"
```

Or set it temporarily for a single session:

```bash
export PYTHONPATH="${PYTHONPATH}:/Volumes/Development/DV/Live/PyKit/Source"
cd /path/to/your/project
bif do 3  # Build with stubs auto-generated
```

### Step 4: Configure Your IDE

#### VSCode Configuration

Create or edit `.vscode/settings.json` in your project:

```json
{
    "python.defaultInterpreterPath": "/usr/local/bin/python3",
    "python.analysis.extraPaths": [
        "/Volumes/Development/DV/Live/PyKit/Source",
        "${workspaceFolder}/Build/.ide/stubs"
    ],
    "python.analysis.stubPath": "${workspaceFolder}/Build/.ide/stubs",
    "python.analysis.typeCheckingMode": "basic",
    "python.linting.enabled": true,
    "[python]": {
        "editor.formatOnSave": true
    }
}
```

Then restart VSCode or reload the window.

#### PyCharm Configuration

1. Open **Settings** (or **Preferences** on macOS)
2. Navigate to **Project: [YourProject] → Python Interpreter**
3. Click the gear icon and select **Show All**
4. Select your Python interpreter and click the **Show Paths** icon (folder tree)
5. Click **+** and add these two paths:
   - `/Volumes/Development/DV/Live/PyKit/Source`
   - `<your-project-path>/Build/.ide/stubs`
6. Click **OK** and close settings

PyCharm will now show type hints and autocomplete for PyKit classes and your model classes.

#### Type Checking with mypy/pyright

Add to your project's `pyproject.toml` or `mypy.ini`:

**pyproject.toml:**
```toml
[tool.mypy]
python_version = "3.10"
mypy_path = "/Volumes/Development/DV/Live/PyKit/Source:Build/.ide/stubs"
strict = true

[tool.pyright]
typeshedPath = ["/Volumes/Development/DV/Live/PyKit/Source", "Build/.ide/stubs"]
```

**mypy.ini:**
```ini
[mypy]
python_version = 3.10
mypy_path = /Volumes/Development/DV/Live/PyKit/Source:Build/.ide/stubs
strict = True
```

Then run type checking:
```bash
mypy Source/
pyright Source/
```

## Usage in Your Code

### Creating Model Classes

Use PyKit's `ModelBase` and `JSONMeta` to create configuration classes:

```python
import pykit

class DatabaseConfig(pykit.ModelBase, metaclass=pykit.JSONMeta):
    """Database configuration loaded from JSON."""

    ALLOWED_JSON_KEYS = {
        'modules': 'myapp.config',  # Module path for class lookup
        1: [
            {'key': 'host', 'cls': 'str', 'default': 'localhost'},
            {'key': 'port', 'cls': 'int', 'default': 5432},
            {'key': 'username', 'cls': 'str'},
            {'key': 'password', 'cls': 'str'},
            {'key': 'database', 'cls': 'str'},
            {'key': 'max_connections', 'cls': 'int', 'default': 10},
            {'key': 'timeout', 'cls': 'int', 'default': 30},
        ]
    }

    def is_local(self) -> bool:
        """Check if database is local."""
        return self.get_host() in ('localhost', '127.0.0.1')
```

### Loading Configuration

Load configuration from JSON files or strings:

```python
# From file
config = DatabaseConfig(config='database.json')

# From string
import json
config_data = json.dumps({
    'host': 'db.example.com',
    'port': 5432,
    'username': 'admin',
    'password': 'secret',
    'database': 'myapp',
})
config = DatabaseConfig(json=config_data)

# Access attributes with IDE autocomplete
print(config.get_host())  # IDE shows: str | None
print(config.host)         # IDE shows: str (with full autocomplete!)
print(config.get_port())   # IDE shows: int | None
```

### Using Logger

```python
import pykit

# Initialize at application startup
pykit.setRootLogger('MyApp')

# Use logger
LOG = pykit.getLogger('mymodule')
LOG.i("Information message")
LOG.w("Warning message")
LOG.e("Error message")
LOG.d("Debug message")
LOG.v("Verbose message")
```

### Working with Git Repositories

```python
from pykit import BRepo

# Clone a repository
repo = BRepo.clone('https://github.com/user/repo.git', 'local/path')

# Get repository status
status = repo.get_status()

# Get current branch
branch = repo.get_current_branch()
```

## Build and Development

### Building Your Project

```bash
# Build with automatic stub generation
bif do 3

# Stubs are generated to: Build/.ide/stubs/
ls -R Build/.ide/stubs/
# Should show: myapp/config.pyi, myapp/models.pyi, etc.
```

### Manual Stub Generation

If needed, manually regenerate stubs:

```bash
python3 -m pykit.stub_generator --scan Source --output-dir Build/.ide/stubs
```

### Cleaning Build

```bash
# Clean build (including generated stubs)
bif clean

# Next build will regenerate stubs
bif do 3
```

## Project Structure

After setup, your project structure looks like:

```
MyProject/
├── bif.js5
├── imap.yml                 # ← Updated to include PyKit
├── Config/
│   ├── vs/
│   │   └── bif/
│   │       └── tip.js5      # ← Now has vs-pykit-Live@tip in needs
│   └── defaults.js5
├── .vscode/
│   └── settings.json        # ← IDE configuration
├── Source/
│   └── myapp/
│       ├── __init__.py
│       ├── config.py        # ← Has ModelBase class
│       ├── models.py        # ← Has ModelBase classes
│       └── main.py
├── Build/
│   └── .ide/
│       └── stubs/           # ← Auto-generated stubs appear here
│           └── myapp/
│               ├── config.pyi
│               └── models.pyi
└── Artifacts/
    └── MyApp+py,...         # Final build artifacts
```

## Troubleshooting

### IDE Shows "Attribute Not Found" Errors

**Problem**: VSCode/PyCharm doesn't recognize model attributes

**Solution**:
1. Verify `Build/.ide/stubs/` contains `.pyi` files
2. Restart your IDE
3. Check IDE configuration includes `Build/.ide/stubs` in paths
4. Run `python3 -m pykit.stub_generator --scan Source --output-dir Build/.ide/stubs` manually

### Import Errors: "No module named 'pykit'"

**Problem**: Python can't find PyKit

**Solution**:
```bash
# Verify PYTHONPATH is set
echo $PYTHONPATH

# Should include: /Volumes/Development/DV/Live/PyKit/Source

# If not, add it:
export PYTHONPATH="${PYTHONPATH}:/Volumes/Development/DV/Live/PyKit/Source"

# Test import
python3 -c "import pykit; print(pykit.__version__)"
```

### Stubs Not Regenerating

**Problem**: Changes to ALLOWED_JSON_KEYS don't appear in stubs

**Solution**:
1. Verify `imap.yml` includes `#GenerateModelStubs` in bundle needs
2. Check that `PYKIT_ROOT` is set correctly
3. Delete `Build/.ide/stubs/` and rebuild:
   ```bash
   rm -rf Build/.ide/stubs
   bif do 3
   ```

### Type Checking Errors with mypy

**Problem**: mypy reports errors in model class usage

**Solution**:
```bash
# Verify mypy can find stubs
mypy --show-traceback Source/

# Regenerate stubs if needed
python3 -m pykit.stub_generator --scan Source --output-dir Build/.ide/stubs

# Run type check again
mypy Source/
```

### "PYKIT_ROOT not found" in Build

**Problem**: Bif can't resolve PYKIT_ROOT

**Solution**:
1. Check `imap.yml` has `env:` section setting `PYKIT_ROOT`
2. Verify the path matches your actual PyKit location
3. Use absolute path, not relative

```yaml
env:
  PYKIT_ROOT: '/Volumes/Development/DV/Live/PyKit'  # ← Absolute path
```

## Advanced Usage

### Customizing Stub Output

You can customize where stubs are generated by modifying `imap.yml`:

```yaml
env:
  PYKIT_STUB_DIR: '{BIF_PRJ_BUILDDIR}/.custom-stubs'  # ← Changed location
```

### Excluding Files from Stub Generation

The stub generator skips files starting with underscore (`_`):
- `Source/myapp/_internal.py` - Skipped
- `Source/myapp/models.py` - Scanned

This is controlled in `stub_generator.py` and follows Python conventions.

### Different Stubs for Different Versions

If you need stubs for multiple ALLOWED_JSON_KEYS versions, the tool uses the latest version:

```python
ALLOWED_JSON_KEYS = {
    'modules': 'myapp.config',
    1: [  # Old version
        {'key': 'name', 'cls': 'str'},
    ],
    2: [  # Current version (used for stubs)
        {'key': 'name', 'cls': 'str'},
        {'key': 'version', 'cls': 'int'},
    ]
}
```

Stubs are generated from version 2.

## FAQs

**Q: Do I need to commit `.pyi` files to git?**
A: Not if you have `#GenerateModelStubs` in your build. They regenerate on every build. You may want to add `Build/.ide/stubs/` to `.gitignore`.

**Q: Can I use PyKit without stub generation?**
A: Yes! Just don't add `#GenerateModelStubs` to your build needs. Everything works the same, but you won't have IDE autocomplete.

**Q: What if I'm using a different build system?**
A: You can still use PyKit. See the PyKit main documentation for non-Bif usage.

**Q: How do I update PyKit?**
A: The version set pins PyKit to `@tip`. To get updates:
```bash
bif update vs-pykit-Live@tip
```

**Q: Can I modify PyKit while developing my project?**
A: Yes! Changes to PyKit source are picked up immediately. Rebuild your project to regenerate stubs.

## Support

For issues with:
- **PyKit library features**: See [Documents/CLAUDE.md](../CLAUDE.md)
- **Stub generation**: See [Documents/IDE_SUPPORT.md](../IDE_SUPPORT.md)
- **Bif build system**: See Bif documentation

## Next Steps

1. Create your first model class (see "Usage in Your Code" above)
2. Build your project: `bif do 3`
3. Open your IDE and enjoy autocomplete!
4. Run type checking: `mypy Source/`
