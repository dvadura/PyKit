#!/usr/bin/env python3
"""
Custom build configuration to redirect intermediate artifacts to Build/ directory.

Once pyproject.toml / setuptools add native support for build-base configuration,
this file can be deleted and configuration moved entirely to pyproject.toml.

Reference: PEP 517/518 (pyproject.toml standard)
"""
from setuptools import setup
import distutils.command.build
import os

class BuildCommand(distutils.command.build.build):
    """Custom build command that directs intermediates to Build/ instead of build/."""

    def initialize_options(self):
        distutils.command.build.build.initialize_options(self)
        self.build_base = 'Build/any/uni'

setup_opts: dict = {"cmdclass": {"build": BuildCommand}}

# Get bif buildid from environment or command
if (buildid := os.getenv('BIF_BUILD_BUILDID', '').strip()):
    setup_opts['options'] = {
        'bdist_wheel': {
            'build_number': buildid
        }
    }

setup(**setup_opts)
