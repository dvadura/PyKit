"""
Utility functions for PyKit providing file operations, type conversions, and directory management.

This module provides a collection of utility functions for common operations including:
- Type checking and conversion (isEmpty, toBool)
- File operations (copyFileWithReplace, writeDataToFile, unzipFile, copyFileTree, moveFiles)
- Directory management (isEmptyDir, changeDir)
- Module loading (getClass, getInstance, getModule)
- Data manipulation (replaceWithDict, flattenList, key4value, ensure_list, ensure_dict)
- System utilities (usleep)
"""
import importlib
import os
import time
import shutil
import pathlib
import zipfile

from .exceptions import ResourceConflictError
from .exceptions import MissingResourceError

__all__ = ['isEmpty', 'isNotEmpty', 'toBool', 'getClass', 'getInstance', 'changeDir', 'usleep',
           'copyFileWithReplace', 'writeDataToFile', 'replaceWithDict', 'key4value', 'flattenList',
           'copyFileTree', 'unzipFile', 'moveFiles', 'ensure_list', 'isEmptyDir', 'isNotEmptyDir',
           'ensure_dict']

__author__ = 'Dennis Vadura <dennis.vadura@gmail.com>'
__status__ = 'production'
__version__ = '1.0.0'


def isEmpty(s):
    """
    Check if a value is empty or falsy.

    For strings, checks if the stripped value is empty. For other types, converts to string
    and checks if stripped result is empty. Handles bool, numeric, list, dict types appropriately.

    Args:
        s: The value to check. Can be any type (str, int, float, list, dict, bool, etc.)

    Returns:
        bool: True if the value is empty or falsy, False otherwise.

    Examples:
        >>> isEmpty('')
        True
        >>> isEmpty('  ')
        True
        >>> isEmpty('hello')
        False
        >>> isEmpty([])
        True
        >>> isEmpty(0)
        True
    """
    if isinstance(s, str):
        return not s.strip()

    if not s:
        return True

    s = str(s)
    return not s.strip()


def isNotEmpty(s):
    """
    Check if a value is not empty and truthy.

    Inverse of isEmpty().

    Args:
        s: The value to check.

    Returns:
        bool: True if the value is not empty, False otherwise.
    """
    return not isEmpty(s)


def changeDir(path: pathlib.Path, log=None) -> pathlib.Path:
    """
    Change the current working directory and return the previous directory.

    Args:
        path (pathlib.Path): The new directory path to change to.
        log: Optional logger instance. If provided, logs the directory change at info level.

    Returns:
        pathlib.Path: The previous current working directory.

    Raises:
        OSError: If the directory change fails or path doesn't exist.

    Examples:
        >>> import pathlib
        >>> old_dir = changeDir(pathlib.Path('/tmp'))
        >>> # Now in /tmp directory
        >>> changeDir(old_dir)  # Change back
    """
    cwd = pathlib.Path.cwd()
    os.chdir(path)

    if log:
        log.i('Set working directory to: %s', path)

    return cwd


def isEmptyDir(path) -> bool:
    """
    Check if a directory is empty.

    Args:
        path: Directory path to check.

    Returns:
        bool: True if the directory is empty, False if it contains files.
              Returns True if the path doesn't exist (non-existent treated as empty).

    Raises:
        ResourceConflictError: If the path is a file instead of a directory.

    Examples:
        >>> isEmptyDir('/tmp/empty_dir')
        True
        >>> isEmptyDir('/tmp/dir_with_files')
        False
    """
    # use not isfile() so that if it is a symlink to a dir
    # then it works.
    if os.path.exists(path) and not os.path.isfile(path):
        # Checking if the directory is empty or not
        if not os.listdir(path):
            return True
        else:
            return False
    elif os.path.isfile(path):
        # it is a file and not a dir
        raise ResourceConflictError(path)

    return True


def isNotEmptyDir(path) -> bool:
    """
    Check if a directory is not empty.

    Inverse of isEmptyDir().

    Args:
        path: Directory path to check.

    Returns:
        bool: True if the directory contains files, False if empty.

    Raises:
        ResourceConflictError: If the path is a file instead of a directory.
    """
    return not isEmptyDir(path)


def toBool(val):
    """Convert a value representation of truth to True or False.
    String True values are 'y', 'yes', 't', 'true', 'on', and '1';
    String false values are 'n', 'no', 'f', 'false', 'off', and '0'.
    Raises ValueError if 'val' is string and cannot be converted.

    bool values are returned as is.

    class values call toBool(), and convert to str(val) if not
    toBool() not defined

    int/float values return False if == 0/0.0
    """
    if isinstance(val, bool):
        return val

    if isinstance(val, object):
        if callable(getattr(val, 'toBool', None)):
            return val.toBool()
        else:
            val = str(val)

    if isinstance(val, str):
        val = val.lower()
        if val in ('y', 'yes', 't', 'true', 'on', '1'):
            return True
        elif val in ('n', 'no', 'f', 'false', 'off', '0'):
            return False
        else:
            raise ValueError("invalid truth value %r" % (val,))

    return False if val == 0 else True


def copyFileWithReplace(src: pathlib.Path, dst: pathlib.Path, terms: dict = None) -> None:
    """
    Copy a file and replace text patterns with specified replacements.

    Reads the source file, replaces text patterns according to the terms dictionary,
    and writes the result to the destination file.

    Args:
        src (pathlib.Path): Source file path to read and copy.
        dst (pathlib.Path): Destination file path to write to.
        terms (dict, optional): Dictionary of replacement patterns. Keys are strings to find,
                               values are strings to replace with. None or empty dict means no replacements.

    Returns:
        None

    Raises:
        MissingResourceError: If the source file doesn't exist or I/O errors occur during read/write.

    Examples:
        >>> import pathlib
        >>> src = pathlib.Path('template.txt')
        >>> dst = pathlib.Path('output.txt')
        >>> copyFileWithReplace(src, dst, {'VERSION': '1.0', 'AUTHOR': 'John'})
    """
    if not src.exists():
        raise MissingResourceError(f'copyFileWithReplace cannot find source file {src}')

    try:
        content = src.read_text()
        modified_content = replaceWithDict(content, terms)
        dst.write_text(modified_content, newline='\n')
    except IOError as e:
        raise MissingResourceError(f'Error reading/writing file: {e}')


def writeDataToFile(dst: pathlib.Path, data: str) -> None:
    """
    Write data to a file.

    Args:
        dst (pathlib.Path): Destination file path to write to.
        data (str): String data to write to the file.

    Returns:
        None

    Raises:
        MissingResourceError: If I/O errors occur during write (permission denied, disk full, etc).

    Examples:
        >>> import pathlib
        >>> dst = pathlib.Path('output.txt')
        >>> writeDataToFile(dst, 'Hello, World!')
    """
    try:
        dst.write_text(data, newline='\n')
    except IOError as e:
        raise MissingResourceError(f'Error writing to file {dst}: {e}')

def unzipFile(src: pathlib.Path, dst: pathlib.Path) -> None:
    """
    Extract a ZIP file to a destination directory.

    Args:
        src (pathlib.Path): Path to the ZIP file to extract.
        dst (pathlib.Path): Destination directory path to extract files to.

    Returns:
        None

    Raises:
        MissingResourceError: If the source ZIP file doesn't exist.

    Examples:
        >>> import pathlib
        >>> unzipFile(pathlib.Path('archive.zip'), pathlib.Path('/extracted'))
    """
    if not src.exists():
        raise MissingResourceError(f'unzipFile cannot find {src}')

    with zipfile.ZipFile(src, 'r') as zip:
        zip.extractall(dst)


def moveFiles(dir1: pathlib.Path | str, dir2: pathlib.Path | str) -> None:
    """
    Move all files from one directory to another.

    Moves (renames) all items in the source directory to the destination directory.

    Args:
        dir1 (pathlib.Path | str): Source directory path. Can be Path object or string.
        dir2 (pathlib.Path | str): Destination directory path. Can be Path object or string.

    Returns:
        None

    Raises:
        MissingResourceError: If source or destination directory doesn't exist.
        ResourceConflictError: If source or destination path is not a directory (is a file).
        MissingResourceError: If I/O errors occur during file movement.

    Examples:
        >>> import pathlib
        >>> moveFiles('/source/dir', '/dest/dir')
        >>> moveFiles(pathlib.Path('/source'), pathlib.Path('/dest'))
    """
    dir1 = pathlib.Path(dir1) if isinstance(dir1, str) else dir1
    dir2 = pathlib.Path(dir2) if isinstance(dir2, str) else dir2

    if not dir1.exists():
        raise MissingResourceError(f'Source directory {dir1} does not exist')
    if not dir1.is_dir():
        raise ResourceConflictError(f'Source path {dir1} is not a directory')
    if not dir2.exists():
        raise MissingResourceError(f'Destination directory {dir2} does not exist')
    if not dir2.is_dir():
        raise ResourceConflictError(f'Destination path {dir2} is not a directory')

    try:
        for item in dir1.iterdir():
            source = item
            dest = dir2 / item.name
            source.rename(dest)
    except IOError as e:
        raise MissingResourceError(f'Error moving files from {dir1} to {dir2}: {e}')


def copyFileTree(src: pathlib.Path, dst: pathlib.Path, dst_exists_ok: bool = True) -> None:
    """
    Recursively copy an entire directory tree.

    Args:
        src (pathlib.Path): Source directory path to copy.
        dst (pathlib.Path): Destination directory path.
        dst_exists_ok (bool, optional): If True and destination exists, overwrites existing files.
                                       If False, raises error if destination exists. Default is True.

    Returns:
        None

    Raises:
        MissingResourceError: If the source directory doesn't exist.

    Examples:
        >>> import pathlib
        >>> copyFileTree(pathlib.Path('/source'), pathlib.Path('/dest'))
    """
    if not src.exists():
        raise MissingResourceError(f'CopyFileTree cannot find {src}')

    src = src.resolve()
    dst = dst.resolve()

    shutil.copytree(src, dst, dirs_exist_ok=dst_exists_ok)

def getClass(module: str, clazz: str):
    """
    Import a module and get a class from it by name.

    Args:
        module (str): Module name (e.g., 'mypackage.mymodule').
        clazz (str): Class name to retrieve from the module.

    Returns:
        type: The class object.

    Raises:
        ImportError: If the module cannot be imported.
        AttributeError: If the class doesn't exist in the module.

    Examples:
        >>> MyClass = getClass('pathlib', 'Path')
        >>> isinstance(MyClass('.'), MyClass)
        True
    """
    module = importlib.import_module(module)
    return getattr(module, clazz)


def getModule(module: str):
    """
    Import and return a module by name.

    Attempts to import a module and returns it, or None if import fails.

    Args:
        module (str): Module name to import (e.g., 'os.path', 'json').

    Returns:
        types.ModuleType: The imported module, or None if import fails.

    Examples:
        >>> os_module = getModule('os')
        >>> os_module is not None
        True
        >>> fake_module = getModule('nonexistent_module_xyz')
        >>> fake_module is None
        True
    """
    try:
        return importlib.import_module(module)
    except (ImportError, ModuleNotFoundError, AttributeError):
        return None


def replaceWithDict(term: str, replacements: dict) -> str:
    """
    Replace multiple text patterns in a string using a dictionary.

    Performs iterative replacements of keys with values from the replacements dictionary.
    Continues replacing until no more matches are found.

    Args:
        term (str): The text to perform replacements on.
        replacements (dict): Dictionary where keys are patterns to find and values are replacements.
                           None values are replaced with empty strings.

    Returns:
        str: The text with all replacements applied.

    Examples:
        >>> replaceWithDict('Hello NAME, you are AGE years old', {'NAME': 'John', 'AGE': '30'})
        'Hello John, you are 30 years old'
    """
    if not term or not replacements:
        return term

    mapped = True
    while mapped:
        mapped = False
        for item in replacements:
            if term.find(item) >= 0:
                repl = replacements[item]
                term = term.replace(str(item), str('' if repl is None else repl))
                mapped = True

    return term


def ensure_list(value) -> list:
    """
    Ensure a value is a list.

    If the value is already a list, returns it as-is. If the value is truthy but not a list,
    wraps it in a list. If the value is falsy, returns an empty list.

    Args:
        value: The value to convert to a list.

    Returns:
        list: A list containing the value, or the value itself if already a list, or empty list if falsy.

    Examples:
        >>> ensure_list([1, 2, 3])
        [1, 2, 3]
        >>> ensure_list('hello')
        ['hello']
        >>> ensure_list(None)
        []
    """
    return value if isinstance(value, list) else [value] if value else []


def ensure_dict(value) -> dict:
    """
    Ensure a value is a dictionary.

    If the value is already a dict, returns it. Otherwise returns an empty dict.

    Args:
        value: The value to convert to a dict.

    Returns:
        dict: The value if it's a dict, otherwise an empty dict.

    Examples:
        >>> ensure_dict({'a': 1})
        {'a': 1}
        >>> ensure_dict('not a dict')
        {}
        >>> ensure_dict(None)
        {}
    """
    return value if isinstance(value, dict) else {}


def key4value(dictionary: dict, value):
    """
    Find the key for a given value in a dictionary.

    Reverses a dictionary to lookup the key by value.

    Args:
        dictionary (dict): The dictionary to search.
        value: The value to look up.

    Returns:
        The key associated with the given value.

    Raises:
        KeyError: If the value doesn't exist in the dictionary.

    Examples:
        >>> key4value({'a': 1, 'b': 2}, 1)
        'a'
        >>> key4value({'a': 1, 'b': 2}, 3)
        Traceback (most recent call last):
            ...
        KeyError: 3
    """
    reversed_dict = dict(zip(dictionary.values(), dictionary.keys()))
    return reversed_dict[value]


def getInstance(module: str, clazz: str, *args, **kwargs):
    """
    Dynamically import a class and create an instance of it.

    Imports a class by module and name, then instantiates it with the provided arguments.

    Args:
        module (str): Module name containing the class.
        clazz (str): Class name to instantiate.
        *args: Positional arguments to pass to the class constructor.
        **kwargs: Keyword arguments to pass to the class constructor.

    Returns:
        An instance of the specified class.

    Raises:
        ImportError: If the module cannot be imported.
        AttributeError: If the class doesn't exist in the module.
        TypeError: If the class cannot be instantiated with the given arguments.

    Examples:
        >>> instance = getInstance('pathlib', 'Path', '.')
        >>> isinstance(instance, type(None))
        False
    """
    clazz = getClass(module, clazz)
    return clazz(*args, **kwargs)


def flattenList(items: list) -> list:
    """
    Recursively flatten a nested list structure.

    Converts a list containing nested lists into a single-level list with all elements.

    Args:
        items (list): A list that may contain nested lists.

    Returns:
        list: A flattened list with no nested lists.

    Examples:
        >>> flattenList([1, [2, 3], [[4, 5], 6]])
        [1, 2, 3, 4, 5, 6]
        >>> flattenList([1, 2, 3])
        [1, 2, 3]
        >>> flattenList([])
        []
    """
    if not items:
        return items

    result = []
    for item in items:
        if isinstance(item, list):
            result.extend(flattenList(item))
        else:
            result.append(item)
    return result


def usleep(microseconds: float | int) -> None:
    """
    Sleep for a specified number of microseconds.

    Convenience function for sleeping durations less than a second.

    Args:
        microseconds (float | int): Number of microseconds to sleep (1,000,000 microseconds = 1 second).

    Returns:
        None

    Examples:
        >>> import time
        >>> start = time.time()
        >>> usleep(100000)  # Sleep for 0.1 seconds
        >>> elapsed = time.time() - start
        >>> elapsed >= 0.1
        True
    """
    time.sleep(microseconds / 1000000)
