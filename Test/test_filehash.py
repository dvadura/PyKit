"""
Basic tests for pykit.filehash module.

Covers:
- FastFileHash class existence
- File hashing operations
"""

import pytest
import sys
import pathlib
import tempfile
import os

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "Source"))

from pykit.filehash import FastFileHash


class TestFastFileHashBasics:
    """Test basic FastFileHash functionality."""

    def test_fastfilehash_class_exists(self):
        """FastFileHash class is defined"""
        assert FastFileHash is not None

    def test_fastfilehash_instantiation(self):
        """FastFileHash can be instantiated with a path"""
        with tempfile.NamedTemporaryFile(delete=False) as f:
            temp_path = pathlib.Path(f.name)

        try:
            hasher = FastFileHash(temp_path)
            assert hasher is not None
        finally:
            os.unlink(temp_path)

    def test_hash_empty_file(self):
        """Can hash an empty file"""
        with tempfile.NamedTemporaryFile(delete=False) as f:
            temp_path = pathlib.Path(f.name)

        try:
            hasher = FastFileHash(temp_path)
            hash_value = hasher.hex_digest()
            assert hash_value is not None
            assert isinstance(hash_value, str)
        finally:
            os.unlink(temp_path)

    def test_hash_small_file(self):
        """Can hash a small file"""
        with tempfile.NamedTemporaryFile(delete=False, mode='w') as f:
            f.write("test content")
            temp_path = pathlib.Path(f.name)

        try:
            hasher = FastFileHash(temp_path)
            hash_value = hasher.hex_digest()
            assert hash_value is not None
            assert isinstance(hash_value, str)
        finally:
            os.unlink(temp_path)

    def test_hash_larger_file(self):
        """Can hash a file larger than buffer"""
        with tempfile.NamedTemporaryFile(delete=False, mode='w') as f:
            # Write 10KB of data
            f.write("x" * 10000)
            temp_path = pathlib.Path(f.name)

        try:
            hasher = FastFileHash(temp_path)
            hash_value = hasher.hex_digest()
            assert hash_value is not None
            assert isinstance(hash_value, str)
        finally:
            os.unlink(temp_path)

    def test_same_content_same_hash(self):
        """Same file content produces same hash"""
        content = "identical content"

        with tempfile.NamedTemporaryFile(delete=False, mode='w') as f1:
            f1.write(content)
            path1 = pathlib.Path(f1.name)

        with tempfile.NamedTemporaryFile(delete=False, mode='w') as f2:
            f2.write(content)
            path2 = pathlib.Path(f2.name)

        try:
            hasher1 = FastFileHash(path1)
            hasher2 = FastFileHash(path2)
            hash1 = hasher1.hex_digest()
            hash2 = hasher2.hex_digest()
            assert hash1 == hash2
        finally:
            os.unlink(path1)
            os.unlink(path2)

    def test_different_content_different_hash(self):
        """Different file content produces different hash"""
        with tempfile.NamedTemporaryFile(delete=False, mode='w') as f1:
            f1.write("content1")
            path1 = pathlib.Path(f1.name)

        with tempfile.NamedTemporaryFile(delete=False, mode='w') as f2:
            f2.write("content2")
            path2 = pathlib.Path(f2.name)

        try:
            hasher1 = FastFileHash(path1)
            hasher2 = FastFileHash(path2)
            hash1 = hasher1.hex_digest()
            hash2 = hasher2.hex_digest()
            assert hash1 != hash2
        finally:
            os.unlink(path1)
            os.unlink(path2)
