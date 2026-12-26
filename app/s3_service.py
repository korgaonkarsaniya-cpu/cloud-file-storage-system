
import os
import boto3

from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)

AWS_REGION = os.getenv("AWS_REGION")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")

if not AWS_REGION:
    raise RuntimeError("AWS_REGION is missing in .env")

if not S3_BUCKET_NAME:
    raise RuntimeError("S3_BUCKET_NAME is missing in .env")

if not AWS_ACCESS_KEY_ID or not AWS_SECRET_ACCESS_KEY:
    raise RuntimeError("AWS credentials are missing in .env")

# Create S3 client
s3_client = boto3.client(
    "s3",
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
)


def upload_file_to_s3(file_object, object_key):
    s3_client.upload_fileobj(
        file_object,
        S3_BUCKET_NAME,
        object_key
    )
    return object_key


def download_file_from_s3(object_key):
    response = s3_client.get_object(
        Bucket=S3_BUCKET_NAME,
        Key=object_key
    )
    return response["Body"].read()


def delete_file_from_s3(object_key):
    s3_client.delete_object(
        Bucket=S3_BUCKET_NAME,
        Key=object_key
    )


def generate_share_url(object_key, expiry_seconds=3600):
    """
    Generate a temporary download link for an S3 object.
    Default expiry: 1 hour.
    """
    return s3_client.generate_presigned_url(
        ClientMethod="get_object",
        Params={
            "Bucket": S3_BUCKET_NAME,
            "Key": object_key
        },
        ExpiresIn=expiry_seconds
    )
