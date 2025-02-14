import os
import uuid 
from locust import HttpUser, task, between
import base64

# Path to your test images
IMAGE_WITH_FACE_PATH = "app/images/test_with_face.png"
IMAGE_WITHOUT_FACE_PATH = "app/images/test_without_face.png"

UPLOAD_WITH_FACE_NAME="upload with face"
UPLOAD_WITHOUT_FACE_NAME="upload without face"

class APILoadTest(HttpUser):
    wait_time = between(1, 5)  # Time in seconds between tasks

    def generate_unique_filename(self, original_filename):
        # Generate a unique filename by appending a UUID to the original filename
        name, ext = os.path.splitext(original_filename)
        unique_filename = f"{name}_{uuid.uuid4().hex}{ext}"
        return unique_filename
    
    def upload_image(self, image_path, name):
        # open the image file and upload it with a unique filename
        with open(image_path, "rb") as f:
            # Generate a unique filename
            unique_filename = self.generate_unique_filename(os.path.basename(image_path))
            files = {'file': (unique_filename, f, 'image/png')}
            # set a unique name for us to identify in the locust UI
            response = self.client.post("/upload/", files=files, name=name)

            # close the file
            f.close()
        return response
    
    def get_face_detection_result(self, task_id):
            response = self.client.get("/upload/results/{task_id}")
            print(f"get face detection result, response: {response.json()}")

                                    
    
    @task
    def test_root_endpoint(self):
        self.client.get("/")

    @task # execute this task with a weight of 1.
    def test_upload_image_endpoint_and_get_status_with_face(self):
        response = self.upload_image(IMAGE_WITH_FACE_PATH, UPLOAD_WITH_FACE_NAME)

        # print(f"Uploading image with face, status code: {response.status_code}")

        if response.status_code == 200:
            task_id = response.json().get("task_id")
            if (task_id):
               result = self.get_face_detection_result()
               print(f"Upload Result: {result}" )

        else:
            print(f"Failed to upload image: {response.status_code}")
    
    @task # execute this task with a weight of 1.
    def test_upload_image_endpoint__and_get_status_without_face(self):
        response = self.upload_image(IMAGE_WITHOUT_FACE_PATH, UPLOAD_WITHOUT_FACE_NAME)

        # print(f"Uploading image without face, status code: {response.status_code}")

        if response.status_code == 200:
            print("response.json() ", response.json())
            task_id = response.json().get("task_id")
            if (task_id):
                result = self.get_face_detection_result()
                print(f"Upload Result: {result}" )
        else:
            print(f"Failed to upload image: {response.status_code}")
    

    # @task
    # def test_get_image_endpoint(self):
    #     # Assuming a file named "test_image.jpg" exists in the database
    #     self.client.get("/image/test_image.jpg")
