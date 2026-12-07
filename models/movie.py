from sqlalchemy import Column, Integer, String, Float
from bd.database import Base


class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(60), nullable=False)
    overview = Column(String(200), nullable=False)
    year = Column(Integer, nullable=False)
    rating = Column(Float, nullable=False)
    category = Column(String(25), nullable=False)