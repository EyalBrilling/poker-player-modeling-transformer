"""Smoke test: proves the package installs and the test runner works."""

import sys

import pokermodel


def test_package_imports():
    assert pokermodel.__version__ == "0.1.0"


def test_python_version_is_pinned():
    assert sys.version_info[:2] == (3, 12)
