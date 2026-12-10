#!/usr/bin/env python3
"""Simple test runner that shows output"""
import sys
import pytest

# Run pytest programmatically
exit_code = pytest.main([
    'tests/test_module3b.py',
    '-v',
    '--tb=short',
    '--color=no'
])

sys.exit(exit_code)
