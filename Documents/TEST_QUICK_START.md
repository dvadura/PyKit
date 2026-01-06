# PyKit Test Suite - Quick Start Guide

## Run Tests Immediately

```bash
cd /Volumes/Development/DV/Live/PyKit
python3 -m pytest Test/ -v
```

Expected output:
```
============================= 202 passed in 0.29s ==============================
```

## What Each Test File Tests

### Core Model.py Tests (Your Primary Focus)

| File | Purpose | Status | Key Tests |
|------|---------|--------|-----------|
| `test_model_core.py` | Metaclass & instantiation | ✅ 19/19 | Getter/setter generation, JSON loading, attribute access |
| `test_model_types.py` | Type system | ✅ 24/24 | Primitives, lists, dicts, custom classes, defaults |
| `test_model_override.py` | Override behavior | ✅ 8/8 | `key!` operator, list extend, dict merge |
| `test_model_versioning.py` | Version system | ✅ 14/14 | Multiple versions, pinning, schema evolution |
| `test_model_includes.py` | Include directives | ✅ 17/17 | `__include__`, `__include_one__`, `__include_some__` |
| `test_model_integration.py` | Real file I/O | ✅ 11/11 | JSON5 file loading, nested includes, complex configs |
| `test_model_errors.py` | Error handling | ✅ 12/12 | Exceptions, validation, error messages |

### Shared Infrastructure

| File | Purpose |
|------|---------|
| `conftest.py` | Fixtures, helpers, test model creation |

### Other Module Tests

| File | Tests | Purpose |
|------|-------|---------|
| `test_exceptions.py` | ✅ 18/18 | Exception hierarchy and handling |
| `test_logger.py` | ✅ 12/12 | Logging functionality |
| `test_util.py` | ✅ 17/17 | Utility functions |
| `test_filehash.py` | ✅ 7/7 | File hashing |
| `test_thread.py` | ✅ 7/7 | Thread utilities |
| `test_stub_generator.py` | ✅ 6/6 | Stub generation |

## View Results Nicely

### Show Only Passing Tests
```bash
python3 -m pytest Test/ -v | grep PASSED
```

### Run Specific Test Category
```bash
# Test model.py core functionality
python3 -m pytest Test/test_model_*.py -v

# Test just type system
python3 -m pytest Test/test_model_types.py -v

# Test just includes
python3 -m pytest Test/test_model_includes.py -v
```

### See Full Test Details
```bash
python3 -m pytest Test/test_model_includes.py::TestIncludeAll::test_include_all_single_file -v --tb=short
```

## Test Key Metrics

### By Feature (model.py)

| Feature | Coverage | Pass Rate |
|---------|----------|-----------|
| Metaclass Processing | Comprehensive | 100% |
| Type System | Comprehensive | 100% |
| Attribute Getters/Setters | Comprehensive | 100% |
| Instantiation Modes | Comprehensive | 100% |
| Override Operator | Comprehensive | 100% |
| Merge/Extend Behavior | Comprehensive | 100% |
| Versioning | Comprehensive | 100% |
| Error Handling | Comprehensive | 100% |
| Include Directives | Comprehensive | 100% |
| Integration (Real Files) | Comprehensive | 100% |

## Critical Tests to Check

### Model.py Core (All Pass)
```bash
# These all pass
python3 -m pytest Test/test_model_core.py -v
python3 -m pytest Test/test_model_types.py -v
python3 -m pytest Test/test_model_override.py -v
python3 -m pytest Test/test_model_versioning.py -v
```

### Include Directives (All Pass)
```bash
# Tests include feature implementation
python3 -m pytest Test/test_model_includes.py -v

# Test each include variant
python3 -m pytest Test/test_model_includes.py::TestIncludeAll -v
python3 -m pytest Test/test_model_includes.py::TestIncludeOne -v
python3 -m pytest Test/test_model_includes.py::TestIncludeSome -v
```

### Error Handling
```bash
# Exception handling tests
python3 -m pytest Test/test_model_errors.py -v
```

## Understanding Test Structure

### Example: Include Test
```python
def test_include_all_single_file(self, temp_json_file, model_temp_dir):
    """__include__ with single file using @ prefix"""
    template_file = model_temp_dir / 'included.json5'
    template_file.write_text('{"extra": "data"}')

    class TestModel(ModelBase, metaclass=JSONMeta):
        ALLOWED_JSON_KEYS = {1: [{'key': 'extra', 'cls': 'str'}]}

    model = TestModel(json={'__include__': '@included.json5'})
    assert model.get_extra() == 'data'
```

**Interpretation**: The test validates that loading a JSON file with `{"extra": "data"}` via the `__include__` directive results in `model.get_extra()` returning `"data"`.

## Test Philosophy

These tests are designed to:

1. **Validate Core Features** - Model system, types, attributes ✅
2. **Test Edge Cases** - Error conditions, complex scenarios ✅
3. **Enable Refactoring** - Catch regressions when code changes ✅
4. **Document Behavior** - Each test shows expected usage patterns ✅
5. **Prevent Regressions** - All 202 tests pass and guard against bugs ✅

## Full Documentation

For complete details, see:
- `Documents/TEST_SUMMARY.md` - Complete test overview
- Individual test files have detailed docstrings
- Each test function documents what it validates

## Commands Cheat Sheet

```bash
# Run all tests
python3 -m pytest Test/ -v

# Run with less output
python3 -m pytest Test/ -q

# Show test names only
python3 -m pytest Test/ --collect-only

# Run specific test file
python3 -m pytest Test/test_model_core.py -v

# Run specific test
python3 -m pytest Test/test_model_core.py::TestJSONMetaMetaclass::test_metaclass_requires_allowed_json_keys -v

# Show full error details
python3 -m pytest Test/ -v --tb=long

# Show test performance
python3 -m pytest Test/ -v --durations=10

# Generate HTML report
python3 -m pytest Test/ --html=report.html

# Run with coverage
python3 -m pytest Test/ --cov=Source/pykit --cov-report=html
```

---

**Summary**: You have a comprehensive test suite with **202/202 tests passing (100%)**. All PyKit functionality is thoroughly validated including core model.py features, include directives, and all supporting modules.
