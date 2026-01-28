# PyKit __init__
#
# provides list of useful functions and sets the default logger class to come from logger.py
#
import logging
from .logger import *

# NOTE: Initialize root logger BEFORE other imports that use pykit.
#       model.py does `import pykit` which creates a circular import.
#       By calling setRootLogger() here, the logger is configured before
#       model.py's import resolves, ensuring logging works correctly.
setRootLogger()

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
           'ThreadIdLogStream', 'DEFAULT_LOG_LEVEL', 'FastFileHash', 'flattenList', 'ThreadSafeList', 'ThreadSafeDict',
           'claude_skill', 'install_claude_skills', 'claude_init', 'stub_generator']

from .util import *
from .exceptions import *
from .model import *
from .thread import *
from .filehash import *
from .skills import claude_skill, install_claude_skills, claude_init
from . import stub_generator
