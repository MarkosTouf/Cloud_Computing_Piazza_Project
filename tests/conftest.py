# We set a test-only secret before running other imports
import os

os.environ["JWT_SECRET"] = "test-only-secret-not-for-piazza_testing-123456789"


import pytest
from fastapi.testclient import TestClient

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app_piazza.database import get_db

from app_piazza.application import create_app

# Create test engine to test database

@pytest.fixture
def client(tmp_path):

    test_engine = create_engine(
        f"sqlite:///{tmp_path / 'piazza-test.db'}",
        connect_args={"check_same_thread": False},
    )

    test_sessions = sessionmaker(bind=test_engine)

    def get_test_db():
        with test_sessions() as session:
            yield session

    piazza_test = create_app(test_engine)

    piazza_test.dependency_overrides[get_db] = get_test_db # override

    try:
        with TestClient(piazza_test) as test_client:
            yield test_client

    finally:
        piazza_test.dependency_overrides.clear() # reverse override
        test_engine.dispose()









