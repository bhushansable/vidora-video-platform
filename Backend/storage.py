
import boto3
import os

from dotenv import load_dotenv

load_dotenv()

B2_KEY_ID = os.getenv("B2_KEY_ID")
B2_APPLICATION_KEY = os.getenv("B2_APPLICATION_KEY")
B2_BUCKET_NAME = os.getenv("B2_BUCKET_NAME")
B2_ENDPOINT = os.getenv("B2_ENDPOINT")
B2_REGION = os.getenv("B2_REGION")



s3 = boto3.client(
    "s3",
    endpoint_url = B2_ENDPOINT,
    aws_access_key_id = B2_KEY_ID,
    aws_secret_access_key = B2_APPLICATION_KEY,
    region_name =B2_REGION
)

def upload_file(file , object_key , content_type):

    file.seek(0)

    s3.upload_fileobj(
        file,
        B2_BUCKET_NAME,
        object_key,
        ExtraArgs = {
            "ContentType" : content_type or "application/octet=stream"
        }
    )

    return object_key




def delete_file(object_key):
    s3.delete_object(
        Bucket=B2_BUCKET_NAME,
        Key=object_key
    )
    return True



