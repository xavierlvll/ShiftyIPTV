import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import text

# Get database URL from environment variable or default to local sqlite
import pathlib; db_dir = pathlib.Path(__file__).parent.parent.parent.parent / "src" / "backend" / "data"; db_dir.mkdir(parents=True, exist_ok=True); DATABASE_URL = f"sqlite+aiosqlite://///{db_dir.absolute()}/shiftyptv.db"

engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)
Base = declarative_base()

async def init_db():
    async with engine.begin() as conn:
        # In a real project, we would use Alembic for migrations
        # For now, we'll create all tables
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
