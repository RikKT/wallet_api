from decimal import Decimal
from uuid import UUID

from app.database import Base, SessioLocal, engine
from app.models import Wallet


TEST_WALLET_ID = UUID(
    "11111111-1111-1111-1111-111111111111",
)

def create_test_wallet() -> None:
    with SessioLocal() as db:
        wallet = db.get(
            Wallet,
            TEST_WALLET_ID,
        )

        if wallet is not None:
            print("Кошелек существует")
            print(f"UUID: {wallet.id}")
            print(f"Баланс: {wallet.balance}")
            return

        wallet = Wallet(
            id = TEST_WALLET_ID,
            balance = Decimal("1000.00"),
        )

        db.add(wallet)
        db.commit()
        db.refresh(wallet)

        print("Кошелек создан")
        print(f"UUID: {wallet.id}")
        print(f"Баланс: {wallet.balance}")

if __name__ == "__main__":
    create_test_wallet()