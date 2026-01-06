# PyKit Build Instructions

This document describes how to build PyKit distributions and where to find the resulting artifacts.

## Quick Start

```bash
# From the project root directory
cd <...>/PyKit

# Build distributions to Artifacts/
python3 -m build --outdir Artifacts
```

## Build Command

### Standard Build

```bash
python3 -m build --outdir Artifacts
```

**What this does:**
- Builds a wheel distribution (`.whl` file)
- Builds a source distribution (`.tar.gz` file)
- Places both in the `Artifacts/` directory
- Intermediate build artifacts go to `Build/` directory (cleaned before next build if needed)

### Clean Build

```bash
# Remove previous builds and rebuild
rm -rf Build Artifacts/*
python3 -m build --outdir Artifacts
```

## Working Directory

All build commands **must be run from the project root directory**:

```bash
<...>/PyKit
```

The build system expects to find:
- `Source/` - Python source packages
- `setup.py` - Build configuration with custom BuildCommand
- `pyproject.toml` - PEP 517/518 build system configuration

## Build Output Location

### Artifacts Directory

Final distributions are placed in:
```
Artifacts/
├── pykit-1.0.0-py3-none-any.whl    (Python wheel)
└── pykit-1.0.0.tar.gz              (Source distribution)
```

### Build Directory (Intermediate)

Intermediate build artifacts are placed in:
```
Build/
├── lib/                    (Compiled Python files)
├── bdist.macosx-14.0-x86_64/  (Platform-specific binaries)
└── [other temporary files]
```

**Note:** The `Build/` directory is safe to delete and will be automatically recreated on the next build.

## Build System Details

### setup.py Configuration

The `setup.py` file contains a custom `BuildCommand` class that:
- Redirects intermediate build artifacts to the `Build/` directory (instead of the default `build/`)
- Keeps the project root clean during development

### pyproject.toml Configuration

The `pyproject.toml` file specifies:
- Build backend: `setuptools.build_meta`
- Package source directory: `Source/`
- Python version requirement: `>= 3.10`
- Dependencies: GitPython, pyjson5, typing-extensions

## Verifying the Build

After building, verify artifacts were created:

```bash
# List the artifacts
ls -lh Artifacts/

# Output should show:
# pykit-1.0.0-py3-none-any.whl
# pykit-1.0.0.tar.gz
```

## Installation from Build Artifacts

### From Wheel (Recommended)

```bash
pip3 install Artifacts/pykit-1.0.0-py3-none-any.whl
```

### From Source Distribution

```bash
pip3 install Artifacts/pykit-1.0.0.tar.gz
```

### From Source (Development)

```bash
# Install in editable/development mode
pip3 install -e <...>/PyKit
```

## Troubleshooting

### Build Fails: Missing Dependencies

Ensure you have the required build tools:

```bash
pip3 install build setuptools wheel
```

### Build Output Goes to Wrong Directory

If you see artifacts in `dist/` instead of `Artifacts/`:
- Ensure you're using `--outdir Artifacts` flag
- Check that you're running from the project root directory
- Verify `setup.py` exists and contains the BuildCommand class

### Clean Slate Build

To start fresh and remove all previous build artifacts:

```bash
rm -rf Build Artifacts/* Source/*.egg-info
python3 -m build --outdir Artifacts
```

## Build System Integration

### Bif Build System

While this project is managed by Bif, the Python distribution builds are performed using standard Python `setuptools` and `build` tools rather than Bif targets. This allows for:
- Standard Python packaging practices
- Easy integration with PyPI and pip
- Clear separation of intermediate and final artifacts

For Bif-related builds, see `bif.js5` and `imap.yml` configuration files.
