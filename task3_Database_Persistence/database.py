
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, DeclarativeBase


# SQLite database file
DATABASE_URL = "sqlite+aiosqlite:///./notes.db"


# Create asynchronous database engine
engine = create_async_engine(
    DATABASE_URL,
    echo=True
)


# Create asynchronous session factory
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)


# Base class for database models
class Base(DeclarativeBase):
    pass


# Database dependency for FastAPI
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


# Create database tables
async def create_tables():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
