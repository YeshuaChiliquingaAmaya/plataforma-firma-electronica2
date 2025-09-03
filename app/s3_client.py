import os
import boto3
from botocore.client import Config
from botocore.exceptions import ClientError

# Leemos la configuración de MinIO desde las variables de entorno
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY")
BUCKET_NAME = "documents"

# Creamos el cliente de S3, apuntando a nuestro endpoint local de MinIO
s3 = boto3.client(
    "s3",
    endpoint_url=MINIO_ENDPOINT,
    aws_access_key_id=MINIO_ACCESS_KEY,
    aws_secret_access_key=MINIO_SECRET_KEY,
    config=Config(signature_version="s3v4")
)

def create_bucket_if_not_exists():
    """
    Comprueba si el bucket 'documents' existe y, si no, lo crea.
    Esto hace que nuestro servicio sea autocontenido y no requiera configuración manual.
    """
    try:
        # El comando 'head_bucket' es una forma ligera de comprobar la existencia
        s3.head_bucket(Bucket=BUCKET_NAME)
        print(f"Bucket '{BUCKET_NAME}' ya existe.")
    except ClientError as e:
        # Si el error es un 404, significa que el bucket no existe
        if e.response["Error"]["Code"] == "404":
            print(f"Bucket '{BUCKET_NAME}' no encontrado. Creándolo...")
            s3.create_bucket(Bucket=BUCKET_NAME)
            print(f"Bucket '{BUCKET_NAME}' creado exitosamente.")
        else:
            # Si es otro error, lo mostramos
            print("Error al comprobar el bucket:", e)
            raise