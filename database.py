from typing import Annotated
from pydantic import BaseModel, constr
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select, Column, LargeBinary
import os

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
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/python_fastapi")

engine = create_engine(DATABASE_URL)

def create_db_and_tables():
    # Drop all tables first (be careful with this in production!)
    SQLModel.metadata.drop_all(engine)
    # Create all tables
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]