from typing import Annotated
import os
from fastapi import FastAPI, HTTPException, File, UploadFile, Depends
from sqlmodel import Field, Session, SQLModel, create_engine, select
from database import Image, create_db_and_tables, get_session

import shutil

app = FastAPI()

# Ensure the uploads directory exists
uploads_dir = "uploads"
os.makedirs(uploads_dir, exist_ok=True)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.post("/upload/")
async def upload_image(file: UploadFile = File(...), session: Session = Depends(get_session)):
    try:
        contents = file.file.read()

        file_location = os.path.join(uploads_dir, file.filename)
        with open(file.filename, 'wb') as f:
            f.write(contents)

        # Store metadata in the database
        image_record = Image(filename=file.filename, file_location=file_location)
        session.add(image_record)
        session.commit()
        session.refresh(image_record)

    except Exception:
        return {"message": "There was an error uploading the file"}
    finally:
        file.file.close()
        
    return {"message": f"Successfuly uploaded {file.filename}"}

# Refactored function to fetch image metadata
def fetch_image_metadata(image_id: int, session: Session):
    image_record = session.get(Image, image_id)
    if not image_record:
        raise HTTPException(status_code=404, detail="Image not found")
    return image_record