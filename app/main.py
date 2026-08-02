from typing import Annotated 
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Wallet
from app.schemas import (
    OperationType,
    WalletOperation,
    WalletResponse,
)


app = FastAPI(  # Создем объект приложения с назвнием и версией
    title= "Wallet API",
    version="1.0.0",
)

DbSession = Annotated[Session, Depends(get_db)]


#создаем POST запрос
@app.post(
    "/api/v1/wallets/{wallet_uuid}/operation",
    response_model=WalletResponse,
)
def change_wallet_balance(
    wallet_uuid: UUID,
    operation: WalletOperation,
    db:DbSession,
) -> WalletResponse:
    with db.begin():
        statement = (
            select(Wallet)
            .where(Wallet.id == wallet_uuid)
            .with_for_update()
        )

        result = db.execute(statement)
        wallet = result.scalar_one_or_none()
    
        if wallet is None:  # если кошелька нет в словаре, то ошибка 404
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Wallet not found",
            )

        if operation.operation_type == OperationType.WITHDRAW:
            if not wallet.balance > operation.amount:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Insufficient funds",
                )
            else:
                wallet.balance -= operation.amount

        if operation.operation_type == OperationType.DEPOSIT:
            wallet.balance += operation.amount

    return WalletResponse(
        wallet_id=wallet.id,
        balance=wallet.balance,
    )

#создаем GET запрос
@app.get( 
    "/api/v1/wallets/{wallet_uuid}",
    response_model=WalletResponse,
)
def get_wallet_balance(
    wallet_uuid: UUID,
    db: DbSession,
) -> WalletResponse:
    wallet = db.get(Wallet, wallet_uuid)
    
    if wallet is None:    # если кошелька нет в словаре, то ошибка 404
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found"
        )

    return WalletResponse(  # возвращяем то количесвто денег на счету у конкретного кошелька 
        wallet_id=wallet.id,
        balance=wallet.balance,
    )
