
from sqlalchemy import Column, Integer, String, Float

from database import Base


# Book Database Model
class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    published_year = Column(Integer, nullable=False)
