from collections.abc import Generator
from decimal import Decimal
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Wallet


TEST_WALLET_ID = UUID(
    "11111111-1111-1111-1111-111111111111"
)

test_engine = create_engine(   # база будет в оперативной памяти
    "sqlite://",  
    connect_args={"check_same_thread": False},  # Эта настройка разрешает использовать SQLite-соединение за пределами одного потока. только тесты
    poolclass=StaticPool,   # StaticPool заставляет тесты повторно использовать одно соединение:
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    expire_on_commit=False,
)


def override_get_db() -> Generator[Session, None, None]:  # создает тестовую ссесию
    with TestingSessionLocal() as db:
        yield db

@pytest.fixture
def wallet_id() -> UUID:
    return TEST_WALLET_ID


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    Base.metadata.create_all(bind=test_engine)

    with TestingSessionLocal() as db:
        wallet = Wallet(
            id=TEST_WALLET_ID,
            balance=Decimal("1000.00")
        )

        db.add(wallet)
        db.commit()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=test_engine)