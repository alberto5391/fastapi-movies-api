import os
from sqlalchemy import create_engine
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

DEFAULT_POSTGRES_URL = (
    "postgresql://dbpelicula_2uvo_user:oCNvbWKpV89Si0UanWshGr2VEtUYtgbL"
    "@dpg-dcbkbckipgvc73b2f7jg-a/dbpelicula_2uvo"
)

databaseUrl = os.getenv("DATABASE_URL", DEFAULT_POSTGRES_URL)

if databaseUrl.startswith("postgres://"):
    databaseUrl = databaseUrl.replace("postgres://", "postgresql://", 1)

if databaseUrl.startswith("sqlite"):
    engine = create_engine(databaseUrl, connect_args={"check_same_thread": False}, echo=True)
else:
    engine = create_engine(databaseUrl)

Session = sessionmaker(bind=engine)

Base = declarative_base()