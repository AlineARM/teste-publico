import os
from minio import Minio

EXTRACT_DIR = "/tmp/upload"
MINIO_ENDPOINT = "minio:9000"
MINIO_ACCESS_KEY = "admin"
MINIO_SECRET_KEY = "admin123"
BUCKET_NAME = "eleicoes-bucket"

def upload():
    client = Minio(
        MINIO_ENDPOINT,
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=False
    )

    for file_name in os.listdir(EXTRACT_DIR):
        if file_name.endswith(".csv"):
            file_path = os.path.join(EXTRACT_DIR, file_name)
            object_name = file_name
            client.fput_object(BUCKET_NAME, object_name, file_path)
            os.remove(file_path)
            print(f"Arquivo {file_path} enviado para {BUCKET_NAME}/{object_name}")


if __name__ == "__main__":
    upload()
