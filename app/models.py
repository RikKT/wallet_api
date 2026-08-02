import uuid 
from decimal import Decimal 

from sqlalchemy import Numeric, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Wallet(Base):
    __tablename__ = "wallets"  # назавние таблицы

    id: Mapped[uuid.UUID] = mapped_column(  # Mapped[uuid.UUID] Означает, что атрибут является полем SQLAlchemy-модели и содержит UUID.
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    balance: Mapped[Decimal] = mapped_column(   # поле баланса данные в виде Decimal 
        Numeric(20, 2),  
        nullable=False,
        default=Decimal("0.00"),
    )