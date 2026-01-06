#!/usr/bin/env python3
"""Generate .pyi stub files for PyKit model classes to enable IDE support.

This tool inspects ALLOWED_JSON_KEYS in model classes and generates corresponding
.pyi (Python stub) files that provide full IDE autocomplete, type checking, and
attribute discovery for dynamically-created attributes.

Usage:
    # Generate stub for a single model class in a specific file
    python stub_generator.py --model MyModel --file path/to/models.py --output path/to/models.pyi

    # Generate stubs for all model classes in a directory
    python stub_generator.py --scan path/to/Source --output path/to/stubs

    # Generate stub programmatically
    from pykit.stub_generator import generate_stub_for_class
    stub_content = generate_stub_for_class(MyModelClass)
"""

import ast
import sys
import pathlib
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass


@dataclass
class FieldSpec:
    """Specification for a model field extracted from ALLOWED_JSON_KEYS."""
    key: str
    cls: str
    valuecls: Optional[str] = None
    default: Any = None
    has_default: bool = False


def extract_json_keys_from_ast(class_node: ast.ClassDef) -> Optional[Dict[int, List[FieldSpec]]]:
    """Extract ALLOWED_JSON_KEYS definition from an AST ClassDef node.

    Args:
        class_node: The AST node for a class definition.

    Returns:
        Dictionary mapping version numbers to lists of FieldSpec objects, or None if not found.
    """
    for item in class_node.body:
        if isinstance(item, ast.Assign):
            for target in item.targets:
                if isinstance(target, ast.Name) and target.id == 'ALLOWED_JSON_KEYS':
                    return _parse_allowed_json_keys(item.value)
    return None


def _parse_allowed_json_keys(value_node: ast.expr) -> Dict[int, List[FieldSpec]]:
    """Parse the value of ALLOWED_JSON_KEYS from an AST node.

    Args:
        value_node: The AST node representing the value of ALLOWED_JSON_KEYS.

    Returns:
        Dictionary mapping version numbers to field specifications.
    """
    result: Dict[int, List[FieldSpec]] = {}

    if not isinstance(value_node, ast.Dict):
        return result

    for key, value in zip(value_node.keys, value_node.values):
        # Look for integer keys (version numbers)
        if isinstance(key, ast.Constant) and isinstance(key.value, int):
            version = key.value
            fields = _parse_fields_from_list(value)
            result[version] = fields

    return result


def _parse_fields_from_list(list_node: ast.expr) -> List[FieldSpec]:
    """Parse a list of field dictionaries from an AST node.

    Args:
        list_node: The AST node representing a list of field specifications.

    Returns:
        List of FieldSpec objects.
    """
    fields: List[FieldSpec] = []

    if not isinstance(list_node, ast.List):
        return fields

    for item in list_node.elts:
        if isinstance(item, ast.Dict):
            field = _parse_field_dict(item)
            if field:
                fields.append(field)

    return fields


def _parse_field_dict(dict_node: ast.Dict) -> Optional[FieldSpec]:
    """Parse a single field specification dictionary.

    Args:
        dict_node: The AST node representing a field specification.

    Returns:
        FieldSpec object or None if required fields are missing.
    """
    data: Dict[str, Any] = {}

    for key, value in zip(dict_node.keys, dict_node.values):
        if isinstance(key, ast.Constant) and isinstance(key.value, str):
            key_name = key.value

            if isinstance(value, ast.Constant):
                data[key_name] = value.value
            elif isinstance(value, ast.Name):
                data[key_name] = value.id
            elif isinstance(value, ast.Attribute):
                data[key_name] = f"{_ast_to_str(value.value)}.{value.attr}"

    if 'key' not in data:
        return None

    key = data['key']
    cls = data.get('cls', key[0].upper() + key[1:] if key else 'Any')
    valuecls = data.get('valuecls', None)
    default = data.get('default', None)
    has_default = 'default' in data

    return FieldSpec(key=key, cls=cls, valuecls=valuecls, default=default, has_default=has_default)


def _ast_to_str(node: ast.expr) -> str:
    """Convert an AST node to a string representation."""
    if isinstance(node, ast.Name):
        return node.id
    elif isinstance(node, ast.Constant):
        return repr(node.value)
    else:
        return "..."


def extract_classes_from_file(file_path: str) -> List[Tuple[str, Optional[Dict[int, List[FieldSpec]]]]]:
    """Extract all classes with ALLOWED_JSON_KEYS from a Python file.

    Args:
        file_path: Path to the Python file to analyze.

    Returns:
        List of tuples (class_name, json_keys_dict).
    """
    try:
        with open(file_path, 'r') as f:
            tree = ast.parse(f.read())
    except Exception as e:
        print(f"Error parsing {file_path}: {e}", file=sys.stderr)
        return []

    results: List[Tuple[str, Optional[Dict[int, List[FieldSpec]]]]] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            json_keys = extract_json_keys_from_ast(node)
            if json_keys:
                results.append((node.name, json_keys))

    return results


def _get_python_type(field_type: str, valuecls: Optional[str] = None) -> str:
    """Convert field type to Python type annotation.

    Args:
        field_type: The field type string.
        valuecls: Optional value class for collections.

    Returns:
        Python type annotation string.
    """
    type_map = {
        'str': 'str',
        'int': 'int',
        'float': 'float',
        'bool': 'bool',
        'list': 'list',
        'dict': 'dict',
        'None': 'None',
    }

    if field_type in type_map:
        base_type = type_map[field_type]
        if valuecls:
            if field_type == 'dict':
                return f"dict[str, {_get_python_type(valuecls)}]"
            elif field_type == 'list':
                return f"list[{_get_python_type(valuecls)}]"
        return base_type

    # For custom classes, use the class name directly
    return field_type


def generate_stub_content(class_name: str, fields: List[FieldSpec]) -> str:
    """Generate .pyi stub file content for a model class.

    Args:
        class_name: Name of the model class.
        fields: List of field specifications.

    Returns:
        The complete .pyi file content.
    """
    lines: List[str] = [
        f'# Stub file for {class_name}',
        '# This file is auto-generated to provide IDE support for dynamically-created attributes',
        '',
        'from typing import Any',
        '',
        f'class {class_name}:',
    ]

    if not fields:
        lines.append('    pass')
    else:
        # Add constructor
        lines.append('    def __init__(self, config: str | None = None, json: str | dict | None = None) -> None: ...')
        lines.append('')

        # Add attributes and methods for each field
        for field in fields:
            field_type = _get_python_type(field.cls, field.valuecls)

            # Add private attribute
            lines.append(f'    {field.key}: {field_type}')

            # Add getter
            lines.append(f'    def get_{field.key}(self) -> {field_type} | None: ...')

            # Add setter
            lines.append(f'    def set_{field.key}(self, value: {field_type}) -> None: ...')

            lines.append('')

        # Add common methods
        lines.append('    def __dir__(self) -> list[str]: ...')
        lines.append('    def __repr__(self) -> str: ...')
        lines.append('    def reset_include_processed(self) -> None: ...')

    return '\n'.join(lines) + '\n'


def generate_stub_file(file_path: str, class_name: str, fields: List[FieldSpec], output_path: Optional[str] = None) -> str:
    """Generate and write a .pyi stub file for a model class.

    Args:
        file_path: Original Python file path.
        class_name: Name of the class.
        fields: List of field specifications.
        output_path: Optional custom output path. If None, uses same path as input but with .pyi extension.

    Returns:
        The path where the stub file was written.
    """
    if output_path is None:
        py_path = pathlib.Path(file_path)
        output_path = str(py_path.with_suffix('.pyi'))

    content = generate_stub_content(class_name, fields)

    with open(output_path, 'w') as f:
        f.write(content)

    print(f"Generated stub file: {output_path}")
    return output_path


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(
        description='Generate .pyi stub files for PyKit model classes',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument('--file', help='Path to Python file to analyze')
    parser.add_argument('--model', help='Name of model class to generate stub for')
    parser.add_argument('--output', help='Output path for stub file')
    parser.add_argument('--output-dir', help='Output directory for stub files (preserves source structure)')
    parser.add_argument('--scan', help='Scan directory recursively for model files')

    args = parser.parse_args()

    if args.scan:
        # Scan directory for Python files
        scan_path = pathlib.Path(args.scan)
        output_base = pathlib.Path(args.output_dir) if args.output_dir else None

        for py_file in scan_path.rglob('*.py'):
            if py_file.name.startswith('_'):
                continue

            classes = extract_classes_from_file(str(py_file))
            for class_name, json_keys in classes:
                if json_keys:
                    # Get the most recent version
                    latest_version = max(json_keys.keys())
                    fields = json_keys[latest_version]

                    if output_base:
                        # Preserve structure: Source/myapp/models.py → stubs/myapp/models.pyi
                        relative_path = py_file.relative_to(scan_path)
                        stub_path = output_base / relative_path.with_suffix('.pyi')
                        stub_path.parent.mkdir(parents=True, exist_ok=True)
                        output = str(stub_path)
                    else:
                        output = None

                    generate_stub_file(str(py_file), class_name, fields, output)

    elif args.file and args.model:
        classes = extract_classes_from_file(args.file)
        for class_name, json_keys in classes:
            if class_name == args.model and json_keys:
                # Get the most recent version
                latest_version = max(json_keys.keys())
                fields = json_keys[latest_version]
                generate_stub_file(args.file, class_name, fields, args.output)
                break
    else:
        parser.print_help()
