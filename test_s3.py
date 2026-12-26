
import os
import boto3
from dotenv import load_dotenv
from botocore.exceptions import ClientError

load_dotenv()

region = os.getenv("AWS_REGION")
bucket_name = os.getenv("S3_BUCKET_NAME")

session = boto3.Session(region_name=region)

try:
    # Identify the AWS account and IAM identity
    sts = session.client("sts")
    identity = sts.get_caller_identity()

    print("AWS credentials are working!")
    print("AWS Identity:", identity["Arn"])

    # Test S3 bucket access
    s3 = session.client("s3")

    s3.head_bucket(Bucket=bucket_name)

    print("SUCCESS: S3 bucket access confirmed!")
    print("Bucket:", bucket_name)
    print("Region:", region)

except ClientError as error:
    print("AWS Error:", error.response["Error"]["Code"])
    print("Message:", error.response["Error"]["Message"])

except Exception as error:
    print("Error:", error)
