import cv2
import numpy as np;
import base64
import matplotlib.pyplot as plt
from app.celery_init import celery 
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@celery.task(name="face_detect")  # Define Celery task
def face_detect(image_data: bytes):    
    # Convert the image data to a NumPy array and load it with OpenCV
    np_img = np.frombuffer(image_data, np.uint8)
    img = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

    # Haar Cascade for face detection
    # Designed specifically for detecting frontal faces in visual input
    face_classifier = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    
    # Convert image to grayscale (improve computational efficiency)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)  # Convert image to grayscale
    face = face_classifier.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

    print(f"detected face: {face}")

    # Draw box around detected faces
    for (x, y, w, h) in face:
        cv2.rectangle(img, (x, y), (x+w, y+h), (255, 0, 0), 2)

    # convert image from grayscale back to color
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    plt.figure(figsize=(20,10))
    plt.imshow(img_rgb)
    plt.axis('off')
    # plt.show()

    # Encode the image with detected faces back to bytes
    _, img_encoded = cv2.imencode('.jpg', img)
    img_base64 = base64.b64encode(img_encoded).decode('utf-8')
    return img_base64
