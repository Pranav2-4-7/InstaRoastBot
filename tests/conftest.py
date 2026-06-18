"""Pytest configuration and fixtures."""

import sys
import os
import pytest
import tempfile
from app.database import DatabaseManager

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture(scope="session")
def db_session():
    """Session-scoped database for property-based tests."""
    with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as f:
        db_path = f.name
    
    manager = DatabaseManager(db_path)
    yield manager
    manager.close()
    try:
        os.unlink(db_path)
    except:
        pass


@pytest.fixture
def db():
    """Function-scoped database for regular tests."""
    with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as f:
        db_path = f.name
    
    manager = DatabaseManager(db_path)
    yield manager
    manager.close()
    try:
        os.unlink(db_path)
    except:
        pass
