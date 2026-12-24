# We set a test-only secret before running other imports
import os

os.environ["JWT_SECRET"] = "test-only-secret-not-for-piazza_testing-123456789"


import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import get_db
from application import create_app
from datetime import datetime, timezone
from business_rules import get_current_time
from test_time import test_clock_initialisation

# Create test engine to test database

@pytest.fixture
def clock(): # sets the value once at each test start. (clock can then be amended within test)
    return {"now":test_clock_initialisation} # 1st Dec 10am 0minutes

@pytest.fixture
def client(tmp_path, clock):

    test_engine = create_engine(
        f"sqlite:///{tmp_path / 'piazza-test.db'}",
        connect_args={"check_same_thread": False},
    )

    test_sessions = sessionmaker(bind=test_engine)

    def get_test_current_time(): # gives the time that the clock has at any given moment in a test. According to either the initialisation of a test start, or a 
        return clock["now"]

    def get_test_db():
        with test_sessions() as session:
            yield session

    piazza_test = create_app(test_engine)

    piazza_test.dependency_overrides[get_db] = get_test_db # override
    piazza_test.dependency_overrides[get_current_time] = get_test_current_time # override


    try:
        with TestClient(piazza_test) as test_client:
            yield test_client

    finally:
        piazza_test.dependency_overrides.clear() # reverse override
        test_engine.dispose()












