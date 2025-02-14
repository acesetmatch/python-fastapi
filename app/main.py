from typing import Annotated
import os
from fastapi import FastAPI, HTTPException, File, UploadFile, Depends
from sqlmodel import Field, Session, SQLModel, create_engine, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import Image, ImageUpload, create_db_and_tables, get_session
from app.face_detection import face_detect
import base64
from sqlalchemy.exc import SQLAlchemyError
from celery.result import AsyncResult


import shutil

app = FastAPI()

@app.on_event("startup")
async def on_startup():
    await create_db_and_tables()
    print(f"Worker started with PID: {os.getpid()}")

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.post("/upload/")
async def upload_image(file: UploadFile = File(...), session: AsyncSession = Depends(get_session)):
    try:
        contents = await file.read()

        image_data = ImageUpload(filename=file.filename, image_data=contents)

        # Check if the image `with the same filename already exists
        existing_image = await session.execute(select(Image).where(Image.filename == file.filename))
        existing_image = existing_image.scalars().first()

        print("existing image: ", existing_image)
        if existing_image:
            raise HTTPException(status_code=400, detail="Image with this filename already exists")
        

        # Store metadata in the database
        try:
            image_record = Image(filename=image_data.filename, image_data=image_data.image_data)
            await session.add(image_record)
            await session.commit()
            await session.refresh(image_record)
        except SQLAlchemyError as e:
            await session.rollback()
            raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

        image_data_base64 = base64.b64encode(image_record.image_data).decode('utf-8')

        result = face_detect.delay(image_record.image_data)

        return {"task_id": result.id} # returns task id so client can poll for result later

        # image_data_bounding_box = face_detect.apply_async(args=[image_record.image_data]).get()

        # return {"status": "success", "id": image_record.id, "filename": image_record.filename, "image_data": image_data_base64, "image_data_bounding_box": image_data_bounding_box, "message": "Image uploaded"}

    except Exception as e:
        return {"message": "There was an error uploading the file", "error": str(e)}
    finally:
        file.file.close()

@app.post("/upload/results/{task_id}")
async def get_face_detection_result(task_id: str):
    result = AsyncResult(task_id)
    if result.ready():
        print("upload results: ", result.get())
        return {"status": "completed", "image": result.get()}

@app.get("/image/{filename}")
async def get_image():
    # Load and process the image
    img = cv2.imread('path_to_your_image.jpg', cv2.IMREAD_GRAYSCALE)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)

    # Create a matplotlib figure
    plt.figure(figsize=(10, 5))
    plt.imshow(img_rgb)
    plt.axis('off')

    # Save the figure to a BytesIO buffer
    buf = BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    plt.close()

    # Return the image as a response
    return Response(content=buf.getvalue(), media_type="image/png")


async def get_image(filename: str, session: Session = Depends(get_session)):
    # Query the image by filename
    image_record = session.exec(select(Image).where(Image.filename == filename)).first()
    
    if image_record is None:
        # If no record is found, raise an HTTP 404 error
        raise HTTPException(status_code=404, detail="Image not found")
    
    # Return the image data as a response with the appropriate media type
    return image_record