from typing import Annotated
import os
from fastapi import FastAPI, HTTPException, File, UploadFile, Depends
from sqlmodel import Field, Session, SQLModel, create_engine, select
from database import Image, ImageUpload, create_db_and_tables, get_session
import base64

import shutil

app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.post("/upload/")
async def upload_image(file: UploadFile = File(...), session: Session = Depends(get_session)):
    try:
        contents = await file.read()

        image_data = ImageUpload(filename=file.filename, image_data=contents)

        # Check if the image with the same filename already exists
        existing_image = session.exec(select(Image).where(Image.filename == file.filename)).first()
        if existing_image:
            raise HTTPException(status_code=400, detail="Image with this filename already exists")
        

        # Store metadata in the database
        image_record = Image(filename=image_data.filename, image_data=image_data.image_data)
        session.add(image_record)
        session.commit() 
        session.refresh(image_record)

        image_data_base64 = base64.b64encode(image_record.image_data).decode('utf-8')

        return {"id": image_record.id, "filename": image_record.filename, "image_data": image_data_base64}

    except Exception as e:
        return {"message": "There was an error uploading the file", "error": str(e)}
    finally:
        file.file.close()

