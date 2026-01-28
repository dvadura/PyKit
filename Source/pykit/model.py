# =====================================================================================================================
# This module provides a metaclass based class abstraction extension that enables JSON input containing
# JSON attributes, lists, and dicts, to be added as Python class attributes with their value initialized
# to their parsed JSON value. In doing so, you can specify python classes to instantiate as values of the attributes.
#
# The classes are specified using a class variable that defines the valid JSON attributes, their value types, and
# their possible default values. This is easier to understand with an example:
#
# class Tool(pykit.ModelBase, metaclass=pykit.JSONMeta):
#     ALLOWED_JSON_KEYS = {
#         'modules': 'pykit:tooling',
#         1: [{'key': 'toolid',  'cls': 'str',  'default': None},
#             {'key': 'silent',  'cls': 'bool', 'default': False},
#             {'key': 'path',    'cls': 'list', 'valuecls': 'str', 'default': []},
#             {'key': 'args',    'cls': 'list', 'valuecls': 'str', 'default': []},
#             {'key': 'options', 'cls': 'list', 'valuecls': 'str', 'default': []},
#             {'key': 'env',     'cls': 'dict', 'valuecls': 'str', 'default': {}},
#             {'key': 'verbose', 'cls': 'list', 'valuecls': 'str', 'default': []},
#             {'key': 'logger',  'cls': 'Logger',},
#             {'key': 'debug',   'cls': 'list', 'valuecls': 'str', 'default': []},],
#     }
#
#     def is_silent(self):
#         return self.get_silent()
#
# The above definition of ALLOWED_JSON_KEYS, specifies:
#
#   1. a list of modules to use for looking up Class definitions
#   2. a version of the object (in this case version 1)
#   3. the list of keys, their class, their valueclss (when appropriate), and a default value
#
# When a class object is defined using the above metaclass, and is decorated with an ALLOWED_JSON_KEYS value
# then creation of an instance of the class results in parsing any supplied JSON input and recursively decorating
# the class with attributes and their values.
#
# Consider the following JSON content found either in a file or in memory as a string:
#   {
#       toolid: 'python3',
#       path:    ['{BIF_TOOLBOX_PATH}'],
#       verbose: [],
#       silent: False,
#       debug:   [],
#       options: ['-m', '{TOOLID}'],
#    },
#
# To get an instance of Tool conditioned by the above JSON input use one of the following:
#     tool = Tool(config='<path_to_config_file>')
# or
#     tool = Tool(json=<json string>)
#
# Once instantiated the instance will have attributes for toolid, silent, path, args, etc. defined and intialized to
# either the JSON specified value or any specified default. If neither a value or default is given the attribute
# is initialized to None. Access to the attributes is possible with auto generated lambdas for the getter and setter.
#
# So for the example above the following are true:
#
# assert tool.get_toolid() == 'python3'
# assert tool.get_silent() == False
# assert tool.is_silent()  == False
#
# Since the parse and value construction follows the structural tree defined by the JSON input, the resulting
# object represents an instance of the tree using Python class instances that are initialized to the values
# obtained from the DOM at their respective locations.
#
# The programmer is thus free from parsing JSON, and can focus on the actual class object abstraction and
# its methods and functionality.
# =====================================================================================================================
from __future__ import annotations

import logging.handlers
from collections import defaultdict
import importlib
import sys
import re
from typing import Any, Dict, List, Optional, Union

from .logger import getLogger
from .util import isEmpty, isNotEmpty

import pathlib
import pyjson5

__all__ = ['ModelException', 'InvalidJSONException', 'ModelList', 'ModelDict', 'JSONMeta', 'ModelBase']

LOG_TAG = 'pykit.JSONModel'

# =====================================================================================================================
# Locally defined and exported exceptions
# =====================================================================================================================
class ModelException(Exception):
    """Exception raised for errors in model parsing and processing.

    This is the base exception for ModelBase-related errors, including JSON parsing failures
    and attribute validation issues.
    """
    def __init__(self, message: str) -> None:
        """Initialize ModelException.

        Args:
            message: The error message describing what went wrong.
        """
        super(ModelException, self).__init__(message)

class InvalidJSONException(Exception):
    """Exception raised when JSON5 parsing fails with detailed error context.

    Provides line number, character position, and context fragment to help locate
    the exact position of the JSON syntax error.
    """
    def __init__(self, message: str, lineno: int, charno: int, fragment: Any) -> None:
        """Initialize InvalidJSONException.

        Args:
            message: Description of the JSON parsing error.
            lineno: The line number where the error occurred (0-indexed).
            charno: The character position where the error occurred.
            fragment: Context surrounding the error (typically a list of tuples with line info).
        """
        self.message = message
        self.lineno = lineno
        self.charno = charno
        self.fragment = fragment
        super(InvalidJSONException, self).__init__(message)

# =====================================================================================================================
# Meta Class that performs the class annotation by decorating at class definition time the desired attributes, their
# defaults and the lambda generated getters and setters for the attributes.
# =====================================================================================================================
class JSONMeta(type):
    """Metaclass for JSON-to-Python-class conversion with typed attributes.

    This metaclass processes the ALLOWED_JSON_KEYS class variable to define typed attributes,
    automatically generate getters and setters, and enable JSON parsing into class instances.

    When a class inherits from ModelBase and uses JSONMeta as its metaclass, the class gains
    the ability to be instantiated from JSON5 input with automatic type checking and conversion.

    Attributes created this way include:
    - Private storage (e.g., _toolid) for the actual value
    - Getter method (e.g., get_toolid()) for safe access
    - Setter method (e.g., set_toolid()) for value assignment
    - Support for default values and type-checked collections
    """
    # Include directive constants - used in both ALLOWED_JSON_KEYS and JSON input
    INCLUDE = '__include__'
    INCLUDE_ALL = '__include_all__'
    INCLUDE_ONE = '__include_one__'
    INCLUDE_SOME = '__include_some__'

    # Version-keyed include storage - for schema-level includes processed by version order
    VERSION_INCLUDE = '__version_include'
    VERSION_INCLUDE_ONE = '__version_include_one'
    VERSION_INCLUDE_SOME = '__version_include_some'

    # Mapping from JSON include directives to version storage
    _INCLUDE_ROUTING = {
        INCLUDE: VERSION_INCLUDE,
        INCLUDE_ALL: VERSION_INCLUDE,
        INCLUDE_ONE: VERSION_INCLUDE_ONE,
        INCLUDE_SOME: VERSION_INCLUDE_SOME,
    }

    MODULE_CACHE = {}
    LOG = getLogger(LOG_TAG)

    # ================================================================================================================
    # Find a module named to contain a class type we are seeking
    # ================================================================================================================
    @staticmethod
    def __locateModule__(module: str) -> Optional[Any]:
        """Import and cache a module by name.

        Uses MODULE_CACHE to avoid repeated imports of the same module. Returns cached
        module if available, otherwise imports and caches it.

        Args:
            module: Module name as a string (e.g., 'pykit.model', 'builtins').

        Returns:
            The imported module object, or None if import fails.
        """
        if module in JSONMeta.MODULE_CACHE:
            return JSONMeta.MODULE_CACHE[module]

        try:
            mod = importlib.import_module(module)
            JSONMeta.MODULE_CACHE[module] = mod
            return mod
        except TypeError:
            return None

    # ================================================================================================================
    # Find a class type definition
    # ================================================================================================================
    @staticmethod
    def __locateClass__(modules: str, cname: str) -> Optional[type]:
        """Locate and return a class definition from the specified module list.

        Searches through a colon-separated list of module names for a class with the given name.
        Logs verbose messages for debugging module and class lookup.

        Args:
            modules: Colon-separated module names to search (e.g., 'builtins:pykit:mymodule').
            cname: Class name to find (e.g., 'Logger', 'Tool').

        Returns:
            The class object if found, None otherwise.
        """

        if isNotEmpty(cname):
            for m in modules.split(':'):
                if module := JSONMeta.__locateModule__(m):
                    try:
                        clazz = getattr(module, cname)
                        # use the efficient version of calling logging, no string interpolation unless log
                        # level is VOMIT
                        JSONMeta.LOG.v('class %s found in module: [%m]', clazz.__name__, m)
                        return clazz
                    except AttributeError:
                        # use the efficient version of calling logging, no string interpolation unless log
                        # level is VOMIT
                        JSONMeta.LOG.v(f'class %s not found in module: [%m]', cname, m)
                else:
                    JSONMeta.LOG.w('module [%s] not found', m)

        return None

    @staticmethod
    def __assign_key_metadata__(namespace: dict, private_key: str, key_class: str,
                                version: int, value_class: Optional[str]) -> None:
        """Assign metadata attributes for a JSON key.

        Creates namespace entries:
        - {private_key}__class: The class type for this attribute
        - {private_key}__schema_version: The schema version defining this attribute
        - {private_key}__vclass: The value class for collections (if provided)
        """
        namespace[f'{private_key}__class'] = key_class
        namespace[f'{private_key}__schema_version'] = version
        if value_class:
            namespace[f'{private_key}__vclass'] = value_class

    @staticmethod
    def __validate_and_warn_class__(namespace: dict, key: str, name: str,
                                    key_class: str, action: str = 'Defining') -> bool:
        """Validate that a class can be located and log warning if not found.

        Args:
            action: 'Defining' or 'Re-defining' (for log message)

        Returns:
            True if class found, False otherwise
        """
        if not JSONMeta.__locateClass__(namespace['_modules'], key_class):
            JSONMeta.LOG.w('%s attribute %s in item %s, the item class [%s] cannot be found',
                           action, key, name, key_class)
            return False
        return True

    # Run through the defined attributes in ALLOWED_JSON_KEYS, and define the necessary attributes in the
    # class type model.
    @staticmethod
    def __process_attributes__(name, pinned, namespace, versions):
        for version, keys in versions:
            # stop at the pinned version
            if version > pinned:
                break

            # otherwise add the found keys, and override the settings.
            for i, item in enumerate(keys):
                key: str = item.get('key', None)
                if key is None:
                    raise KeyError(
                        f"In item {name}, version {version} of ALLOWED_JSON_KEYS item {i+1} must provide the attribute 'key'")

                key_default_value = item.get('default', None)
                if key_default_value == 'None':
                    key_default_value = None

                # key class defaults to the key capitalized; eg:
                #   key = 'config' => key_class = 'Config'
                #
                key_class = item.get('cls', key[0].upper() + key[1:])
                value_class = item.get('valuecls', None)

                # Check if this is an include directive - route to version-keyed storage
                private_key = f'_{key}'
                if key in JSONMeta._INCLUDE_ROUTING:
                    version_key = JSONMeta._INCLUDE_ROUTING[key]
                    JSONMeta.__validate_and_warn_class__(namespace, key, name, key_class, 'Defining')
                    namespace[version_key][version].append((key_class, key_default_value))
                # New key does not exist yet
                elif namespace.get(private_key, None) is None:
                    JSONMeta.__assign_key_metadata__(namespace, private_key, key_class, version, value_class)
                    JSONMeta.__validate_and_warn_class__(namespace, key, name, key_class, 'Defining')

                    namespace[private_key] = key_default_value

                    # Allow user to override get/set for attribute in code. If a definition exists then don't
                    # install the lambda.
                    get_attr = f'get_{key}'
                    set_attr = f'set_{key}'
                    if namespace.get(get_attr, None) is None:
                        namespace[f'get_{key}'] = lambda s, d=None, k=key: getattr(s, f'_{k}', d)

                    if namespace.get(set_attr, None) is None:
                        namespace[f'set_{key}'] = lambda s, v, k=key: setattr(s, f'_{k}', v)
                        namespace[f'__set_{key}_lambda'] = True
                # Possible override of previous key, check that version was set, do nothing if no version
                # as then the user supplied the attribute.
                elif (kver := namespace.get(f'{private_key}__schema_version', None)) and kver <= version:
                    JSONMeta.__assign_key_metadata__(namespace, private_key, key_class, version, value_class)
                    JSONMeta.__validate_and_warn_class__(namespace, key, name, key_class, 'Re-defining')

                    namespace[private_key] = key_default_value

                    # Replace the set_{key} lambda if we set it in the first place. the get_{key} is either as
                    # defined by the user or as set previously by the lambda, it does not change.
                    set_attr = f'set_{key}'
                    if namespace.get(f'__set_{key}_lambda', False):
                        namespace[f'set_{key}'] = lambda s, v, k=key: setattr(s, f'_{k}', v)

    # __new__ gets invoked first for classes that inherit from ModelBase and are
    # tagged with JSONMeta as their metaclass.
    #
    #     JSONMeta.__new__(name, bases, namespace) is called BEFORE
    #     the tagged class __new__/__init__ methods.
    #
    # This allows for the definition of the class to be modified prior to
    # any instances of the class being created. Any tagged class's metaclass
    # is initialized exactly once. If the metaclass defines a __call__ method
    # then that method is invoked when making an instance of the tagged
    # class.
    #
    # Hence __call__ below simply creates an instance of the class, initializes
    # it and returns the resulting instance.
    def __new__(cls, name, bases, namespace, **kwargs):
        allowed = namespace.get('ALLOWED_JSON_KEYS', None)
        if allowed is None:
            raise ValueError(f"{cls.__name__} must define ALLOWED_JSON_KEYS")

        if len(allowed) == 0:
            return super().__new__(cls, name, bases, namespace)

        pinned = allowed.get('pinned', sys.maxsize)

        namespace['_modules'] = ':'.join(['builtins', namespace['__module__'], allowed.get('modules', '.')])
        namespace['_dom'] = {}
        namespace[JSONMeta.VERSION_INCLUDE] = defaultdict(list)
        namespace[JSONMeta.VERSION_INCLUDE_ONE] = defaultdict(list)
        namespace[JSONMeta.VERSION_INCLUDE_SOME] = defaultdict(list)

        versions = {k: v for k, v in allowed.items() if isinstance(k, int)}
        sorted_versions = sorted(versions.items())

        JSONMeta.__process_attributes__(name, pinned, namespace, sorted_versions)
        return super().__new__(cls, name, bases, namespace)

    # gets invoked second but by default does nothing
    def __init__(self, name, bases, namespace, **kwargs):
        assert isinstance(self, JSONMeta)
        super().__init__(self)

    # gets invoked when an instance of the annotated class is created.
    def __call__(cls, *args, **kwargs):
        instance = cls.__new__(cls, **kwargs)

        if not isinstance(instance, cls):
            return None

        instance.__init__(*args, **kwargs)
        return instance

# =====================================================================================================================
# The annotated model base class performs the heavy lifting of parsing the JSON and initializing each instance to
# the attribute values as found in the parsed DOM.
#
# This is also where the module list is expanded and used to find an appropriate class to instantiate when an atribute
# value is specified as being something other than a primitive python type. For example, in the simple example at the
# top of this file, the Logger type would be looked up in the module list and if found instantiated from there
# using the dom as found at that point.
# =====================================================================================================================
class ModelBase():
    """Base class for JSON-to-Python class conversion with typed attributes.

    This class works with JSONMeta to enable parsing JSON5 configurations into Python class instances
    with automatic type checking, validation, and nested object instantiation.

    Classes that inherit from ModelBase and use JSONMeta as their metaclass gain:
    - Automatic JSON parsing from files or strings
    - Typed attribute access with getters/setters
    - Support for nested models and collections
    - Include directive support for modular configurations
    - Comprehensive error reporting with line numbers

    Attributes:
        TEMPLATEDIR: Base directory for template file resolution (default: './templates')
        DISTDIR: Distribution/output directory (default: './')
    """
    TEMPLATEDIR = './templates'
    DISTDIR = './'

    # ================================================================================================================
    # Load the JSON and parse it, returing the dom.
    # ================================================================================================================
    @staticmethod
    def __loadJSON__(config_file: str, indent: str = '', report_missing: bool = True, throw_only: bool = False) -> Dict[str, Any]:
        """Load and parse a JSON5 configuration file.

        Reads a JSON5 file and parses it into a Python dictionary. Provides detailed error reporting
        including line numbers and character positions for syntax errors.

        Args:
            config_file: Path to the JSON5 file to load.
            indent: String prefix for log messages (used for nested includes).
            report_missing: If True, log an error when file doesn't exist (default: True).
            throw_only: If True, only throw exceptions without logging (default: False).

        Returns:
            Parsed JSON as a Python dictionary.

        Raises:
            ModelException: If file doesn't exist, can't be read, or is not a JSON object.
            InvalidJSONException: If JSON parsing fails with detailed error context.
        """
        LOG = getLogger(LOG_TAG)
        if isEmpty(config_file):
            msg = 'Config file name null or empty'
            LOG.e("%s%s", indent, msg)
            raise ModelException(msg)

        file = pathlib.Path(config_file)
        if not file.exists():
            if report_missing:
                msg = f'Config file "{config_file}" does not exist'
                if not throw_only:
                    LOG.e("%s%s", indent, msg)
            raise ModelException(msg)

        LOG.i("%sParsing file: %s", indent, config_file)

        try:
            content = file.read_text()
        except IOError as e:
            raise ModelException("Failed to parse JSON input, error is: {}".format(str(e)))

        try:
            dom = pyjson5.decode(content)
            LOG.v("%sDOM is: %s", indent, str(dom))

            if not isinstance(dom, dict):
                raise ModelException("Parsed {}\n Model must begin with a top-level dictionary.".format(config_file))
        except pyjson5.Json5Exception as e:
            count = 0
            lines = content.splitlines()
            vals = [int(s) for s in re.findall(r'\b\d+\b', e.message)]
            i = 0
            for i,line in enumerate(lines):
                count += len(line)+1
                if count >= vals[0]:
                    break

            context = [(i, lines[max(0, i-1)]), (i+1, lines[min(i,len(lines))])]
            raise InvalidJSONException("Failed to parse JSON input from [{}], failure at character '{}', line number {}".format(config_file, e.character, i+1),
                                       i, vals[0], context)
        return dom


    # ================================================================================================================
    # Get instance of a class
    # ================================================================================================================
    @staticmethod
    def __get_instance__(clazz: type, value: Any) -> Any:
        """Instantiate a class with the given value.

        Creates an instance of the specified class, passing the value as an argument.
        Wraps instantiation errors with ModelException for consistent error reporting.

        Args:
            clazz: The class to instantiate.
            value: The value to pass to the class constructor.

        Returns:
            An instance of clazz initialized with value.

        Raises:
            ModelException: If instantiation fails.
        """
        try:
            return clazz(value)
        except Exception as e:
            raise ModelException(f'Failed to create {clazz.__name__} instance, value is: {value}')

    # ================================================================================================================
    # Check class annotation (we allow or'ed class types in the definition)
    # ================================================================================================================
    @staticmethod
    def isinstance_annotated(val: Any, annotation: str) -> bool:
        """Check if a value's type matches the given annotation string.

        Supports both single type names (e.g., 'str') and or'ed type names (e.g., 'str|int').
        Performs whitespace-tolerant comparison of class names.

        Args:
            val: The value whose type should be checked.
            annotation: Type annotation string, optionally containing '|' as a type separator.

        Returns:
            True if the value's class name matches the annotation, False otherwise.

        Example:
            >>> isinstance_annotated("hello", "str")
            True
            >>> isinstance_annotated(42, "str|int")
            True
        """
        cls_name = val.__class__.__name__

        if '|' in annotation:
            for tp in annotation.split('|'):
                if tp.strip() == cls_name:
                    return True
            return False

        return annotation.strip() == cls_name

    # ================================================================================================================
    # Populate an attribute value
    # ================================================================================================================
    @staticmethod
    def __get_attribute_value__(modules: str, cls: str, vcls, value, is_meta=False):
        clazz = JSONMeta.__locateClass__(modules, cls)

        if is_meta or clazz is None or value is None:
            return value

        # check if we have a value cls of some type, if not then we either have a single instance
        # of a class or a list of a number of instances of that item, or it is just a generic list of
        # stuff, in which case return the list.
        if not vcls:
            try:
                # first if the value is a single item (i.e. not a list of things) then return a single item
                if not isinstance(value, list):
                    return ModelBase.__get_instance__(clazz, value)

                # value is a list, so if clazz is also just a list then return the value as is.
                if clazz is list:
                    return value

                # otherwise return a list of clazz intialized with the value items in value.
                return [ModelBase.__get_instance__(clazz, v) for v in value if v]
            except Exception as e:
                msg = f'Could not locate/create value of type: "{cls}" due to:\n{str(e)}'
                if not isinstance(e, ModelException):
                    msg += f',\n   Error: {e}'
                # else:
                #     msg += f',\n   Class: {cls}'
                raise ModelException(msg)

        # Now we have a value class that says each item must be of a certain value.
        # First check if cls is a dict and return a dict of items where each value is
        # converted into an instance of vcls.
        if cls == 'dict':
            return {k: ModelBase.__get_attribute_value__(modules, vcls, None, v) for k, v in value.items()}

        if cls == 'list':
            if isinstance(value, list):
                return [ModelBase.__get_attribute_value__(modules, vcls, None, v) for v in value]
            if ModelBase.isinstance_annotated(value, vcls):
                return [value]
            msg = f'Value {value} (type: {type(value).__name__}) does not match list value_class {vcls}.'
            raise ModelException(msg)

        return clazz(value)

    # ================================================================================================================
    # Process a single include directive.
    # ================================================================================================================
    def __load_include_list(self, inclist: list, indent='', all=True, one=True):
        if not isinstance(inclist, list):
            return

        # Flatten inclist: each item can be a string or tuple (name, paths)
        # For __include_one__ and __include_some__, we treat the entire list as candidates
        flat_paths = []
        for item in inclist:
            paths = item[1] if isinstance(item, tuple) else item
            if isinstance(paths, str):
                flat_paths.append(paths)
            elif isinstance(paths, list):
                flat_paths.extend(paths)

        found_some = False
        error_msgs = ""
        for incfile in flat_paths:
            #                      A O
            # __include_all___  :: T T
            # __include_one__   :: F T
            # __include_some__  :: F F
            try:
                if incfile.startswith('@'):
                    incfile = str(pathlib.Path(ModelBase.TEMPLATEDIR) / incfile[1:])
                self.__parse_dom__(ModelBase.__loadJSON__(incfile, indent, all, one), indent + ' --')

                # Mark success
                found_some = True

                # __include_one__: stop after first successful file
                if not all and one:
                    return  # Exit completely - don't process more files
            except InvalidJSONException as e:
                raise e
            except Exception as e:
                # __include_all__: any failure is an error
                if all:
                    raise ModelException(f'Could not load required include item [{incfile}] from: {flat_paths}:\n{str(e)}')
                # __include_one__ / __include_some__: continue on failure
                error_msgs += f'{incfile}: {e}\n'
                continue

        # __include_one__: must find at least one file
        if one and not found_some:
            raise ModelException(f'Could not load at least one include item from: {flat_paths}:\n{error_msgs}')
        # __include_some__: no error even if no files found (all=False, one=False)

    # ================================================================================================================
    # Process a single include directive and make sure its value is a list
    # ================================================================================================================
    def __process_inc_directive(self, inclist, indent='', all=True, one=True):
        if not inclist:
            return

        if isinstance(inclist, str):
            inclist = [inclist]

        self.__load_include_list(inclist, indent, all, one)

    def __process_schema_include_directives(self, indent=''):
        """Process schema-level include directives defined in ALLOWED_JSON_KEYS.

        This method handles include directives that are defined at the class schema level
        (in ALLOWED_JSON_KEYS) as opposed to those specified in the JSON input itself.
        Schema-level includes are processed BEFORE JSON-level includes, allowing base
        configurations to be established before runtime overrides.

        Include directives in ALLOWED_JSON_KEYS are organized by schema version number,
        enabling version-controlled configuration layering. Includes are processed in
        version order (lowest first), so newer schema versions can override earlier ones.

        Three include directive types are supported:
            __include__ / __include_all__: All listed files must exist and be loaded.
                Raises an error if any file is missing.
            __include_one__: Loads the first file found from the list.
                Raises an error if no files are found.
            __include_some__: Loads all files that exist, silently skips missing ones.
                Never raises an error for missing files.

        The '_default_include_processed' flag prevents re-processing during recursive
        __parse_dom__ calls that occur when included files are loaded.

        Args:
            indent: String prefix for log messages (used for nested include visualization).
        """
        if getattr(self, '_default_include_processed', False):
            return

        setattr(self, '_default_include_processed', True)
        if (incs := getattr(self, JSONMeta.VERSION_INCLUDE, None)) and incs:
            for k in sorted(incs.keys()):
                self.__process_inc_directive(incs[k], indent)

        if (incs := getattr(self, JSONMeta.VERSION_INCLUDE_ONE, None)) and incs:
            for k in sorted(incs.keys()):
                self.__process_inc_directive(incs[k], indent, False, True)

        if (incs := getattr(self, JSONMeta.VERSION_INCLUDE_SOME, None)) and incs:
            for k in sorted(incs.keys()):
                self.__process_inc_directive(incs[k], indent, False, False)

    def __parse_dom__(self, dom, indent=''):
        """Parse JSON DOM and populate instance attributes with values.

        This is the core method that transforms parsed JSON into typed Python attributes.
        It handles two distinct sources of include directives:

        1. Schema-level includes (processed first via __process_schema_include_directives):
           Defined in ALLOWED_JSON_KEYS using keys like '__include__', '__include_one__',
           '__include_some__'. These are organized by schema version and processed in
           version order, establishing base configuration before any JSON input is applied.

        2. JSON-level includes (processed during DOM iteration):
           Specified directly in the JSON input using the same directive keys. These are
           processed as encountered during DOM traversal, allowing runtime configuration
           to include additional files.

        Processing order ensures schema defaults are established first, then JSON input
        can override or extend those defaults. The '!' suffix on any key forces override
        rather than merge for list/dict values.

        For each non-include key in the DOM:
        - Looks up the expected class type from the schema (_{key}__class)
        - Converts the JSON value to the appropriate Python type
        - For lists/dicts without '!' suffix, merges with existing values
        - For scalar values or with '!' suffix, replaces existing values

        Args:
            dom: Parsed JSON dictionary to process.
            indent: String prefix for log messages (used for nested include visualization).

        Raises:
            ModelException: If DOM contains keys not defined in ALLOWED_JSON_KEYS.
        """
        self.__process_schema_include_directives(indent)

        if not dom:
            return

        for k, v in dom.items():
            if override := (k[-1] == '!'):
                k = k[:-1]

            private_key: str = f'_{k}'

            # Handle JSON-level include directives
            if k in (JSONMeta.INCLUDE, JSONMeta.INCLUDE_ALL):
                self.__process_inc_directive(v, indent + ' -- ', True, True)
                continue
            elif k == JSONMeta.INCLUDE_ONE:
                self.__process_inc_directive(v, indent + ' -- ', False, True)
                continue
            elif k == JSONMeta.INCLUDE_SOME:
                self.__process_inc_directive(v, indent + ' -- ', False, False)
                continue

            # -----------------------------------------------------------------------------------------------------
            # NOTE: Always commit with the two lines below commented out.
            #
            #       Use this spot to catch config parse handling of interest. Just check if k == some key, and set
            #       a breakpoint on pass. To enable, uncomment the two lines below and edit the condition.
            # -----------------------------------------------------------------------------------------------------
            # if k == 'platform':
            #     pass

            # skip assigning a value to any schema defined key that has a version that is higher
            # than the dsl version the app is saying it is.
            schema_version: str = f'{private_key}__schema_version'
            if hasattr(self, schema_version):
                key_version = getattr(self, schema_version)
                if key_version > self._dsl_version:
                    continue

            if hasattr(self, private_key):
                key_class = getattr(self, f'{private_key}__class', 'str')
                value_class = getattr(self, f'{private_key}__vclass', None)
                value = self.__get_attribute_value__(self._modules, key_class, value_class, v)
                cur_value = getattr(self, private_key, None)

                if cur_value and not override:
                    if isinstance(cur_value, list) and isinstance(value, list):
                        cur_value.extend(value)
                        value = cur_value
                    elif isinstance(cur_value, dict) and isinstance(value, dict):
                        cur_value.update(value)
                        value = cur_value

                setattr(self, private_key, value)
            else:
                msg = f'Input for instance of class "{self.__class__.__name__}" contains undefined '
                msg += f'attribute [{k}] with value [{v}]'
                raise ModelException(msg)

    # ================================================================================================================
    # Initialize the class instance
    # ================================================================================================================
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self._dsl_version = kwargs.pop('dsl_version', sys.maxsize)
        config = kwargs.pop('config', None)
        json = args[0] if len(args) > 0 else kwargs.pop('json', None)

        dom = json
        if json is not None:
            if isinstance(json, str):
                dom = pyjson5.decode(json)
        elif config is not None:
            dom = ModelBase.__loadJSON__(config)

        self._dom = dom
        self.__parse_dom__(dom)
        return

    # ================================================================================================================
    # Output ourselves in a readable form
    # ================================================================================================================
    def __repr__(self) -> str:
        items = [
            f'{a[1:]}: {v}'
            for a, v in self.__dict__.items()
            if not (a[0] != '_' and len(a) <= 1) and not (len(a) > 5 and a[-5:] == 'class')
        ]
        return '{' + ', '.join(items) + '}'

    # ================================================================================================================
    # Utility method to reset whether includes were processed.
    # ================================================================================================================
    def reset_include_processed(self) -> None:
        setattr(self, '_default_include_processed', False)

    # ================================================================================================================
    # Support for IDE attribute discovery via __getattr__ and __dir__
    # ================================================================================================================
    def __getattr__(self, name: str) -> Any:
        """Provide IDE-friendly attribute access for dynamically-created attributes.

        This method handles access to attributes created by the metaclass when they're accessed
        as properties. It supports accessing both private attributes and their getter methods.

        Args:
            name: The attribute name being accessed.

        Returns:
            The attribute value or a getter method if available.

        Raises:
            AttributeError: If the attribute doesn't exist.
        """
        # Try to get the private attribute directly
        private_name = f'_{name}'
        if private_name in self.__dict__:
            return self.__dict__[private_name]

        # Try to find a getter method
        getter_name = f'get_{name}'
        if hasattr(self.__class__, getter_name):
            return getattr(self, getter_name)

        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'")

    def __dir__(self) -> List[str]:
        """List all available attributes including dynamically-created ones.

        This method helps IDEs provide autocomplete by exposing all available attributes,
        including those created by the metaclass from ALLOWED_JSON_KEYS.

        Returns:
            A sorted list of all available attributes and methods.
        """
        # Get standard attributes and methods
        attrs = set(object.__dir__(self))

        # Add dynamically-created attributes and their getters
        for attr_name in self.__dict__:
            if attr_name.startswith('_') and not attr_name.startswith('__'):
                # Remove leading underscore for the public-facing name
                public_name = attr_name[1:]
                attrs.add(public_name)
                # Also add the getter method name
                attrs.add(f'get_{public_name}')
                attrs.add(f'set_{public_name}')

        return sorted(list(attrs))


# ================================================================================================================
# Wrapped dict used for a consistent debug output
# ================================================================================================================
class ModelDict(dict):
    """Dictionary subclass with consistent debug output formatting.

    Provides a cleaner __repr__ for debugging by formatting as "key: value, ..." instead
    of Python's default dictionary representation.
    """
    def __repr__(self) -> str:
        """Return a formatted string representation of the dictionary.

        Returns:
            String formatted as "{key: value, key: value}" without type name prefix.
        """
        return '{' + ', '.join(f'{k}: {v}' for k, v in self.items()) + '}'


# ================================================================================================================
# Wrapped list used for a consistent debug output
# ================================================================================================================
class ModelList(list):
    """List subclass with consistent debug output formatting.

    Provides a cleaner __repr__ for debugging by formatting as "[item, item, ...]" instead
    of Python's default list representation with type names.
    """
    def __repr__(self) -> str:
        """Return a formatted string representation of the list.

        Returns:
            String formatted as "[item, item, ...]" without type name prefix.
        """
        return '[' + ', '.join(str(item) for item in self) + ']'
