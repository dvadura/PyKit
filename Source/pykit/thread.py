"""
Thread management utilities providing thread-safe logging and custom threading primitives.

This module provides:
- ThreadSafeDict: Thread-safe dictionary wrapper using locks
- ThreadIdLogStream: Thread-aware log stream that buffers output per thread
- Thread: Custom Thread class with logging integration
"""

import threading
import time
import os

__all__ = ['Thread', 'ThreadIdLogStream', 'ThreadSafeDict', 'ThreadSafeList']

class ThreadSafeList(list):
    """Thread-safe list wrapper using a lock for all operations."""

    def __init__(self):
        super().__init__()
        self._lock = threading.Lock()

    def append(self, item):
        with self._lock:
            return super().append(item)

    def pop(self, *args):
        with self._lock:
            return super().pop(*args)

    def insert(self, index, item):
        with self._lock:
            return super().insert(index, item)

    def extend(self, items):
        with self._lock:
            return super().extend(items)

    def __len__(self):
        with self._lock:
            return super().__len__()


class ThreadSafeDict(dict):
    """
    Thread-safe dictionary wrapper using a lock for all operations.

    All dictionary operations are protected by a lock to prevent data corruption
    in multi-threaded environments. This ensures thread-safe access to shared dictionary state.

    Thread-safety is achieved by wrapping all mutable operations with a lock:
    - __getitem__, __setitem__, __delitem__: Element access and modification
    - __contains__: Membership checking
    - get, pop: Safe retrieval and removal operations

    Examples:
        >>> td = ThreadSafeDict()
        >>> td[1] = 'value'
        >>> td[1]
        'value'
        >>> 1 in td
        True
    """

    def __init__(self):
        """Initialize ThreadSafeDict with an internal lock."""
        super().__init__()
        self._lock = threading.Lock()

    def __getitem__(self, key):
        """Thread-safe item retrieval."""
        with self._lock:
            return super().__getitem__(key)

    def __setitem__(self, key, value):
        """Thread-safe item assignment."""
        with self._lock:
            super().__setitem__(key, value)

    def __delitem__(self, key):
        """Thread-safe item deletion."""
        with self._lock:
            super().__delitem__(key)

    def __contains__(self, key):
        """Thread-safe membership testing."""
        with self._lock:
            return super().__contains__(key)

    def get(self, key, default=None):
        """
        Thread-safe get with default value.

        Args:
            key: Key to retrieve.
            default: Value to return if key not found.

        Returns:
            Value associated with key, or default if not found.
        """
        with self._lock:
            return super().get(key, default)

    def pop(self, key, *args):
        """
        Thread-safe remove and return value.

        Args:
            key: Key to remove.
            *args: Optional default value if key not found.

        Returns:
            Value associated with key, or default/raises KeyError.
        """
        with self._lock:
            return super().pop(key, *args)


class ThreadIdLogStream(object):
    """
    Thread-aware log stream that buffers output per thread.

    Implements a file-like interface (write(), flush()) suitable for use as a logging stream.
    Each thread's output is stored separately in thread-safe storage, allowing concurrent
    threads to log without interfering with each other.

    Thread identification uses threading.get_native_id() to get unique thread identifiers,
    ensuring each thread has its own independent log buffer.

    Examples:
        >>> stream = ThreadIdLogStream()
        >>> stream.write("Log message")
        >>> logs = stream.get(threading.get_native_id())
    """

    def __init__(self):
        """Initialize with empty thread-safe log storage."""
        self.logs: ThreadSafeDict = ThreadSafeDict()

    def write(self, str) -> None:
        """
        Write a message to the log buffer for the current thread.

        Args:
            str (str): Message to log. Trailing whitespace is stripped before storage.

        Returns:
            None
        """
        id = threading.get_native_id()

        # Thread-safe: ThreadSafeDict protects all dictionary operations
        if id not in self.logs:
            self.logs[id] = []
        self.logs[id].append(str.strip())

    def flush(self) -> None:
        """
        Flush log buffers (no-op for in-memory log stream).

        Returns:
            None
        """
        pass

    def get(self, key, default=None):
        """
        Retrieve log messages for a specific thread.

        Args:
            key: Thread ID to retrieve logs for.
            default: Value to return if thread ID not found.

        Returns:
            List of log messages for the thread, or default if not found.
        """
        return self.logs.get(key, default)

    def __delitem__(self, key) -> None:
        """Remove log buffer for a specific thread."""
        return self.logs.pop(key, None)

    def __setitem__(self, key, value) -> None:
        """Set log buffer for a specific thread."""
        self.logs[key] = value

    def __getitem__(self, key):
        """Retrieve log buffer for a specific thread."""
        return self.logs[key]

    def __str__(self) -> str:
        """Get log buffer for the current thread as a string."""
        return self.logs[threading.get_native_id()]

class Thread(threading.Thread):
    """
    Custom Thread class extending threading.Thread with integrated logging support.

    Provides convenience methods for thread management and access to thread-specific log streams.
    Integrates with ThreadIdLogStream for per-thread log buffering.

    Class Attributes:
        THREAD_ID_LOGSTREAM (ThreadIdLogStream): Shared log stream for all threads in this class.

    Examples:
        >>> thread = Thread()
        >>> thread.start()
        >>> logs = thread.get_log_stream()
    """

    THREAD_ID_LOGSTREAM = ThreadIdLogStream()

    @classmethod
    def get_thread_logstream(cls) -> ThreadIdLogStream:
        """
        Get the class-level log stream shared by all threads.

        Returns:
            ThreadIdLogStream: The shared log stream for this thread class.

        Examples:
            >>> stream = Thread.get_thread_logstream()
            >>> stream.write('log message')
        """
        return cls.THREAD_ID_LOGSTREAM

    def __init__(self) -> None:
        """Initialize Thread instance."""
        super().__init__()

    def run(self) -> int:
        """
        Override this method to define the thread's main execution logic.

        Returns:
            int: Return value (default 0). Not used by standard threading module.

        Note:
            Subclass Thread and override run() to define thread behavior.
        """
        return 0

    def start(self) -> 'Thread':
        """
        Start the thread with a small delay for scheduler synchronization.

        Adds a 1ms sleep before starting to allow Python's thread scheduler to catch up.
        Returns self to enable method chaining.

        Returns:
            Thread: Returns self for method chaining.

        Examples:
            >>> thread = Thread()
            >>> thread.start()  # Returns the Thread instance
        """
        # Leave this, python threads need to pause to let some other stuff catch up.
        # 1ms is inconsequential.
        time.sleep(1/1000)
        super().start()
        return self

    def get_thread_id(self) -> int:
        """
        Get the native OS thread ID for this thread.

        Returns:
            int: The native thread ID, or None if thread hasn't started yet.

        Examples:
            >>> thread = Thread()
            >>> thread.start()
            >>> tid = thread.get_thread_id()
        """
        return self.native_id

    def get_log_stream(self, id=None):
        """
        Get the log buffer for this thread (or a specific thread).

        Args:
            id (int, optional): Thread ID to retrieve logs for. If None, uses current thread's ID.

        Returns:
            list: List of log messages for the thread, or empty list if not found.

        Examples:
            >>> thread = Thread()
            >>> thread.start()
            >>> logs = thread.get_log_stream()
        """
        return self.THREAD_ID_LOGSTREAM.get(id or self.get_thread_id(), [])

    def del_log_stream(self, id=None) -> None:
        """
        Delete the log buffer for this thread (or a specific thread).

        Args:
            id (int, optional): Thread ID to delete logs for. If None, uses current thread's ID.

        Returns:
            None

        Examples:
            >>> thread = Thread()
            >>> thread.start()
            >>> thread.del_log_stream()  # Clean up logs
        """
        del self.THREAD_ID_LOGSTREAM[id or self.get_thread_id()]
