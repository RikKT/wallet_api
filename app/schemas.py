# СХЕМЫ ДАННЫХ

from decimal import Decimal
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field

# Enum - перечисление допустимых значений
# содержит допустимые типы операций
# FastAPI не пропустит значение ADD, потому что его нет в OperationType.

class OperationType(str, Enum):  # тип операций
    DEPOSIT = "DEPOSIT"  # пополнить
    WITHDRAW = "WITHDRAW" # вывести


# описывет JSON который должен прислать клиент
# {
#   "operation_type": "DEPOSIT",
#   "ampunt": "1000"#   
# }
class WalletOperation(BaseModel):
    operation_type: OperationType
    # Decimal - денежный тип данных
    # ограничения (проверка) данных 
    # сумма должна быть больше 0, максимум 20 знаков, и 2 знака после запятой
    amount: Decimal = Field(
        gt = 0,
        max_digits=20,
        decimal_places=2,
    ) 

class WalletResponse(BaseModel):
    wallet_id: UUID
    balance: Decimal
