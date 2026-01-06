# PyKit __init__
#
# provides list of useful functions and sets the default logger class to come from logger.py
#
import logging
from .logger import *

# Package metadata
__version__ = '1.0.0'
__author__ = 'Dennis Vadura'
__email__ = 'dennis.vadura@gmail.com'

__all__ = ['__version__', 'VOMIT', 'NOTICE', 'HERE', 'CALLER', 'funcName', 'getLogger', 'setRootLogger', 'getRootLogger',
           'mapDefaultLogLevel', 'isEmptyDir', 'isNotEmptyDir',
           'DLog', 'isEmpty', 'isDebug', 'isNotEmpty', 'toBool', 'getClass', 'getInstance', 'changeDir',
           'copyFileTree', 'unzipFile', 'moveFiles', 'getLoggerDict', 'ensure_list', 'ensure_dict',
           'PyKitError', 'MissingResourceError', 'ResourceConflictError', 'copyFileWithReplace', 'writeDataToFile',
           'ModelException', 'ModelList', 'ModelDict', 'replaceWithDict', 'JSONMeta', 'ModelBase', 'Thread',
           'ThreadIdLogStream', 'DEFAULT_LOG_LEVEL', 'FastFileHash', 'flattenList']

from .util import *
from .exceptions import *
from .model import *
from .thread import *
from .filehash import *

# NOTE: setRootLogger() should be called explicitly by the application if needed.
# It is no longer called automatically at import time to avoid module-level side effects
# and potential circular import issues.
#
# Example usage:
#   import pykit
#   pykit.setRootLogger('MyApp')  # Call this once at application startup
