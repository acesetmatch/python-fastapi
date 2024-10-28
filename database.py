from typing import Annotated
from pydantic import BaseModel, constr
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select , Column, LargeBinary

# Pydantic model
class ImageUpload(BaseModel):
    filename: str
    image_data: bytes  # Assume this will be passed if necessary (could be optional)

# DB Model
class Image(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    filename: str = Field(index = True)
    image_data: bytes = Field(sa_column=Column(LargeBinary)) 

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False} ## allows FastAPI to use SQLite database in different threads
engine = create_engine(sqlite_url, connect_args=connect_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]