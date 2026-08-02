# Настраиваем подключение к базе 

import os
from collections.abc import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"] 

# Engine — центральный объект SQLAlchemy для соединения с базой данных. 
# Он знает адрес базы и предоставляет подключения, когда они требуются приложению.

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={
        "connect_timeout": 5,
    },
)


# Session — рабочий сеанс взаимодействия с базой данных.
# Session — рабочая область для операций с базой. Через нее идет взаимодествие с базой. Поиск, добавление, получение данных

SessioLocal = sessionmaker(
    bind=engine,  #  испльзуем engine созданный нами ранее
    autoflush=False,   # не будем автоматом отправлять промежуточные изменения
    expire_on_commit=False,  # После commit() объект не станет автоматически «просроченным».
)


class Base(DeclarativeBase):   # Базовый класс моделей, все будут наследоватся от него
    pass
#  Через Base SQLAlchemy собирает информацию о таблицах приложения.


def get_db() -> Generator[Session, None, None]:  # функция создает сессию,
                                                 # передает её эндпоинту
                                                 # после завершения закрывает сессию      
    with SessioLocal() as db:
        yield db    # yield временно возвращает значение, но сохраняет состояние функции.