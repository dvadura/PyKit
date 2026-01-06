"""
Fast file hashing utility providing efficient hash computation with performance/security tradeoffs.

This module provides a FastFileHash class that computes cryptographic hashes of files
while trading off perfect fidelity for speed. Large files are hashed using a sparse
sampling approach that checks the beginning, end, and periodic sections.
"""

__all__ = ['FastFileHash']

import hashlib
import pathlib
import os
from io import BufferedReader

from typing_extensions import BinaryIO

from pykit import UnexpectedValueError


class FastFileHash:
    """
    Compute fast file hashes with performance-security tradeoff.

    This class provides efficient file hashing that trades off fidelity for speed:
    - Files < 4096 bytes: Hashed entirely (perfect accuracy)
    - Files >= 4096 bytes: Sampled hashing (sparse mode)
        * First 4096 bytes always included
        * Last 16 bytes always included
        * 16-byte samples taken at 128-byte intervals throughout the file
        * File size always included in hash

    This approach catches most code changes efficiently while missing single-byte
    changes outside the sampled regions. Suitable for detecting file modifications
    in development/testing, not suitable for cryptographic verification.

    Attributes:
        FULL_HASH_THRESHOLD (int): Files below this size are fully hashed (4096 bytes).
        BLOCK_SIZE (int): Size of blocks sampled from large files (16 bytes).
        SEEK_SIZE (int): Interval between samples in large files (128 bytes).
        EMPTY_FILE_DATA (str): Fixed string used for empty file hashing.

    Examples:
        >>> import pathlib
        >>> from pykit.filehash import FastFileHash
        >>> hasher = FastFileHash(pathlib.Path('myfile.py'))
        >>> hash_value = hasher.hex_digest()
        >>> print(hash_value)
        'abc123def456...'
    """
    FULL_HASH_THRESHOLD = 4096
    EMPTY_FILE_DATA = 'This file is empty.'
    BLOCK_SIZE = 16
    SEEK_SIZE = 128

    def __init__(self, path: pathlib.Path, size: int = 0, algorithm: str = 'sha256') -> None:
        """
        Initialize FastFileHash instance.

        Args:
            path (pathlib.Path): Path to the file to hash.
            size (int, optional): Known file size in bytes. If 0 (default), size is determined from file.
                                If provided and >= FULL_HASH_THRESHOLD, uses sparse hashing mode.
            algorithm (str, optional): Hash algorithm name ('sha256', 'md5', etc). Default is 'sha256'.

        Examples:
            >>> import pathlib
            >>> hasher = FastFileHash(pathlib.Path('myfile.py'))
            >>> hasher = FastFileHash(pathlib.Path('large_file.bin'), size=1000000, algorithm='md5')
        """
        super().__init__()
        self._path = path
        self._algorithm = algorithm
        self._size = size

    def hex_digest(self) -> str:
        """
        Compute and return the hexadecimal digest of the file.

        Returns:
            str: Hexadecimal string representation of the file hash.

        Raises:
            UnexpectedValueError: If path is empty or invalid.
            OSError: If file cannot be read.

        Examples:
            >>> import pathlib
            >>> hasher = FastFileHash(pathlib.Path('test.txt'))
            >>> digest = hasher.hex_digest()
            >>> len(digest)  # SHA256 produces 64 hex chars
            64
        """
        if not self._path:
            raise UnexpectedValueError('Path is empty')

        try:
            with open(self._path, 'rb') as file:
                if self._size == 0 or self._size > FastFileHash.FULL_HASH_THRESHOLD:
                    digest = self.compute_sparse_file_digest(hashlib.new(self._algorithm), file)
                else:
                    digest = self._compute_full_file_digest(hashlib.new(self._algorithm), self._size, file)
        except Exception as e:
            raise e

        return digest.hexdigest()

    def seed_digest(self, digest) -> None:
        """
        Seed a digest object with file size information.

        Updates the digest with the file size, ensuring that files of different sizes
        will produce different hashes even with identical content.

        Args:
            digest: A hashlib digest object to update with size information.

        Returns:
            None

        Examples:
            >>> import hashlib
            >>> digest = hashlib.sha256()
            >>> hasher = FastFileHash(pathlib.Path('test.txt'), size=1024)
            >>> hasher.seed_digest(digest)
        """
        # Seed with the length of the file, this way if length changed, we should get a different hash
        digest.update(bytes(f'size: {self._size}', 'utf-8'))

    def _compute_full_file_digest(self, digest, size: int, file: BufferedReader) -> any:
        """
        Compute digest for entire file up to specified size.

        Reads the entire file (or up to specified size) into memory and updates the digest.

        Args:
            digest: A hashlib digest object to update.
            size (int): Maximum number of bytes to read from the file.
            file (BufferedReader): Open file object to read from.

        Returns:
            The updated digest object.

        Internal use only - called by hex_digest() and compute_sparse_file_digest().
        """
        buf = bytearray(size)
        view = memoryview(buf)

        self.seed_digest(digest)
        size = file.readinto(buf)

        if size > 0:
            digest.update(view[:size])
        else:
            digest.update(bytes(FastFileHash.EMPTY_FILE_DATA, 'utf-8'))

        return digest

    def compute_sparse_file_digest(self, digest, file: BufferedReader) -> any:
        """
        Compute sparse digest for large files using sampled blocks.

        For large files, computes hash using:
        1. First 4096 bytes (full hash threshold)
        2. Periodic 16-byte samples at 128-byte intervals through the file
        3. Last 16 bytes of the file
        4. File size information

        This trades perfect accuracy for speed, suitable for detecting code changes
        in development but not for cryptographic verification.

        Args:
            digest: A hashlib digest object to update.
            file (BufferedReader): Open file object to read from.

        Returns:
            The updated digest object.

        Internal use only - called by hex_digest().

        Note:
            Always includes the first FULL_HASH_THRESHOLD bytes in the digest.
            Many times the start of a file includes a version stamp or commit log entry
            which helps differentiate files even when hashing without known length.
        """
        buf = bytearray(FastFileHash.BLOCK_SIZE)
        view = memoryview(buf)

        # seed and compute the digest of the first 4k block (always)
        self.seed_digest(digest)
        self._compute_full_file_digest(digest, FastFileHash.FULL_HASH_THRESHOLD, file)

        # compute a sparce digest for the remainder
        while True:
            # read a BLOCK_SIZE chunk and update the digest
            size = file.readinto(buf)

            # if at the end read he last BLOCK_SIZE in the file
            if size == 0:
                # always finish by using the last bytes of the file as well.
                file.seek(0, os.SEEK_END)
                file_size = file.tell()
                # Only seek back if file is larger than BLOCK_SIZE
                if file_size >= FastFileHash.BLOCK_SIZE:
                    file.seek(-FastFileHash.BLOCK_SIZE, os.SEEK_END)
                size = file.readinto(buf)
                digest.update(view[:size])
                break

            # update digest and seek to next offset
            digest.update(view[:size])
            file.seek(FastFileHash.SEEK_SIZE - FastFileHash.BLOCK_SIZE, os.SEEK_CUR)

        # return digest
        return digest
