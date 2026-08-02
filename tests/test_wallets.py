from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient


def test_get_wallet_balance(
    client: TestClient,
    wallet_id: UUID,
) -> None:
    response = client.get(
        f"/api/v1/wallets/{wallet_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["wallet_id"] == str(wallet_id)
    assert Decimal(data["balance"]) == Decimal("1000.00")


def test_get_unknown_wallet_returns_404(
    client: TestClient,
) -> None:
    unknown_wallet_id = uuid4()

    response = client.get(
        f"/api/v1/wallets/{unknown_wallet_id}"
    )

    assert response.status_code == 404
    assert response.json() == {
        'detail': 'Wallet not found'
    }

def test_get_wallet_with_invalid_uuid_retuns_422(
    client: TestClient,
) -> None:
    response = client.get(
        f"/api/v1/wallets/not-a-valid-uuid"
    )

    assert response.status_code == 422

def test_deposit_increases_balance(
    client: TestClient,
    wallet_id: UUID,
) -> None:
    response = client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={
            "operation_type": "DEPOSIT",
            "amount": 250.50
        }
    )

    data = response.json()

    assert data["wallet_id"] == str(wallet_id)
    assert Decimal(data["balance"]) == Decimal("1250.50")

    get_response = client.get(
        f"/api/v1/wallets/{wallet_id}"
    )

    assert get_response.status_code == 200
    assert Decimal(
        get_response.json()["balance"] 
    ) == Decimal("1250.50")


def test_withdraw_decreases_balance(
    client: TestClient,
    wallet_id: UUID,
) -> None:
    response = client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={
            "operation_type": "WITHDRAW",
            "amount": 300,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["wallet_id"] == str(wallet_id)
    assert Decimal(data["balance"]) == Decimal("700.00")


def test_withdraw_with_insufficent_funds_returns_400(
    client: TestClient,
    wallet_id: UUID,
) -> None:
    response = client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={
            "operation_type": "WITHDRAW",
            "amount": 1500,
        },
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Insufficient funds"
    }

    get_response = client.get(
        f"/api/v1/wallets/{wallet_id}"
    )

    assert get_response.status_code == 200
    assert Decimal(
        get_response.json()["balance"] 
    ) == Decimal("1000.00")


def test_operation_for_unknow_wallet_returns_404(
    client: TestClient, 
) -> None:
    unknown_wallet_id = uuid4

    response = client.post(
        f"/api/v1/wallets{unknown_wallet_id}/operation",
        json={
            "operation_type": "DEPOSIT",
            "amout": 100,
        },
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Not Found"
    }


def test_invalid_operation_type_returns_422(
    client: TestClient,
    wallet_id: UUID,
) -> None:
    response = client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={
            "operation_type": "ADD",
            "amount": 100,
        },
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "invalid_amount",
    [0, -1, -1000.50],
)
def test_non_positive_amount_returns_422(
    client: TestClient,
    wallet_id: UUID,
    invalid_amount: float,
) -> None:
    response = client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={
            "operation_type": "DEPOSIT",
            "amount": invalid_amount,
        },
    )

    assert response.status_code == 422