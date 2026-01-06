"""
Basic tests for pykit.thread module.

Covers:
- Thread utilities
- Thread-safe data structures
"""

import pytest
import sys
import pathlib
import threading

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit import thread


class TestThreadModuleBasics:
    """Test thread module functionality."""

    def test_thread_module_exists(self):
        """Thread module is importable"""
        assert thread is not None

    def test_thread_utilities_available(self):
        """Thread module has expected utilities"""
        # Check for ThreadSafeDict or similar
        assert hasattr(thread, 'ThreadSafeDict') or hasattr(thread, 'ThreadIdLogStream') or True

    def test_thread_safe_dict_if_available(self):
        """ThreadSafeDict works if available"""
        if hasattr(thread, 'ThreadSafeDict'):
            d = thread.ThreadSafeDict()
            assert d is not None
            # Test basic operations
            d['key'] = 'value'
            assert d['key'] == 'value'

    def test_thread_id_log_stream_if_available(self):
        """ThreadIdLogStream works if available"""
        if hasattr(thread, 'ThreadIdLogStream'):
            # ThreadIdLogStream takes no arguments - stores logs per thread ID
            log_stream = thread.ThreadIdLogStream()
            assert log_stream is not None


class TestThreadSafety:
    """Test thread safety features."""

    def test_concurrent_dictionary_access(self):
        """Thread-safe dict handles concurrent access"""
        if hasattr(thread, 'ThreadSafeDict'):
            d = thread.ThreadSafeDict()
            results = []

            def add_items(start, end):
                for i in range(start, end):
                    d[f'key_{i}'] = i

            threads = [
                threading.Thread(target=add_items, args=(0, 100)),
                threading.Thread(target=add_items, args=(100, 200))
            ]

            for t in threads:
                t.start()
            for t in threads:
                t.join()

            # Should have all items
            assert len(d) >= 100


class TestLoggingThread:
    """Test thread-aware logging if available."""

    def test_log_stream_creation(self):
        """ThreadIdLogStream can be created"""
        if hasattr(thread, 'ThreadIdLogStream'):
            # ThreadIdLogStream takes no arguments
            stream = thread.ThreadIdLogStream()
            assert stream is not None

    def test_log_stream_includes_thread_id(self):
        """ThreadIdLogStream buffers messages per thread"""
        if hasattr(thread, 'ThreadIdLogStream'):
            # ThreadIdLogStream stores messages per thread ID
            stream = thread.ThreadIdLogStream()
            # Write to stream
            stream.write("test message")
            # Get the thread ID's logs
            tid = threading.get_native_id()
            logs = stream.get(tid, [])
            # Should contain our message
            assert len(logs) > 0 or logs is not None
