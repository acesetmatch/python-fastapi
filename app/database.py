from typing import Annotated
from pydantic import BaseModel, constr
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, SQLModel, select, Column, LargeBinary
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import os
from sqlalchemy.pool import QueuePool

# Pydantic model
class ImageUpload(BaseModel):
    filename: str
    image_data: bytes  # Assume this will be passed if necessary (could be optional)

# DB Model
class Image(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    filename: str = Field(index = True)
    image_data: bytes = Field(sa_column=Column(LargeBinary))

# Get database URL from environment variable or use default
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/python_fastapi")

engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,
    pool_timeout=30
)


def create_db_and_tables():
    try:
        # Try creating tables without dropping first
        SQLModel.metadata.create_all(engine)
    except Exception as e:
        print(f"Error creating tables: {e}")
        raise

async def get_session():
    async with AsyncSession(engine) as session:
        yield session

SessionDep = Annotated[AsyncSession, Depends(get_session)]